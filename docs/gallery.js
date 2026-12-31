'use strict';
(() => {
  const $ = (selector, root = document) => root.querySelector(selector);
  const all = (selector, root = document) => Array.from(root.querySelectorAll(selector));
  const selected = (control, value) => control.setAttribute('aria-pressed', String(value));
  const phaseButtons = (group, phase) => {
    all('[data-phase]', group).forEach(el => selected(el, el.dataset.phase === phase));
  };
  let noticeTimer;
  function toast(message) {
    const box = $('#notice');
    box.textContent = message;
    box.classList.add('shown');
    clearTimeout(noticeTimer);
    noticeTimer = setTimeout(() => box.classList.remove('shown'), 2300);
  }
  const storageKey = 'scene-pack-themes.saved.v1';
  const saves = all('[data-save]');
  const readSaved = () => {
    try {
      const value = JSON.parse(localStorage.getItem(storageKey));
      return new Set(Array.isArray(value) ? value.filter(k => typeof k === 'string') : []);
    } catch { return new Set(); }
  };
  let saved = readSaved();
  const refresh = () => {
    for (const el of saves) {
      const on = saved.has(el.dataset.save);
      el.title = on ? '取消收藏' : '收藏';
      el.setAttribute('aria-label', el.title + el.dataset.title);
      selected(el, on);
    }
    if (filter) filter();
  };
  let filter;
  for (const el of saves) {
    el.addEventListener('click', () => {
      const key = el.dataset.save, on = saved.has(key);
      if (on) saved.delete(key);
      else saved.add(key);
      try {
        localStorage.setItem(storageKey,JSON.stringify([...saved]));
        toast(on ? '已取消收藏' : '已收藏到此浏览器');
      } catch { toast('浏览器未允许存储，仅本页有效'); }
      refresh();
      if (el.closest('[hidden]')) $('[data-category-filter="saved"]')?.focus();
    });
  }
  window.addEventListener('storage', event => {
    if (event.key === storageKey || event.key === null) { saved = readSaved(); refresh(); }
  });
  window.addEventListener('pageshow', event => {
    if (event.persisted) { saved = readSaved(); refresh(); }
  });
  async function copy(value, message) {
    try {
      await navigator.clipboard.writeText(value);
      toast(message);
    } catch { window.prompt('请手动复制', value); }
  }
  for (const el of all('[data-copy]')) el.onclick = () => copy(el.dataset.copy, '已复制 SHA-256');
  const share = $('[data-share]');
  if (share) share.onclick = () => copy(location.href,'已复制当前预览链接');

  function catalogue() {
    const box = $('.feature'), slides = all('.slide',box);
    const phases = all('[data-phase]',box);
    let index = 0;
    function display(i, phase) {
      index = (i + slides.length) % slides.length;
      slides.forEach((slide,n) => { slide.hidden = n !== index; });
      const active = slides[index];
      phase = phase || active.dataset.current;
      active.dataset.current = phase;
      phaseButtons(box,phase);
      const image = $('.panorama',active);
      const base = active.dataset.slide;
      const path = 'images/' + base + '/' + phase + '.webp';
      if (image.getAttribute('src') !== path) image.src = path;
      $('.open-theme',active).href = base + '/?phase=' + phase;
      $('#position').textContent = String(index+1).padStart(2,'0');
    }
    all('[data-move]',box).forEach(el => el.onclick = () => display(index + Number(el.dataset.move)));
    phases.forEach(el => el.onclick = () => display(index,el.dataset.phase));
    box.addEventListener('keydown', event => {
      if (event.altKey || event.metaKey || event.ctrlKey) return;
      if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
        event.preventDefault();
        display(index+(event.key === 'ArrowRight' ? 1 : -1));
      }
    });
    let start;
    box.addEventListener('touchstart', e => {
      const t = e.touches[0];
      start = e.touches.length === 1 && !e.target.closest('button,a') ? [t.clientX,t.clientY] : null;
    }, {passive:true});
    box.addEventListener('touchend', e => {
      if (!start) return;
      const dx = e.changedTouches[0].clientX-start[0], dy = e.changedTouches[0].clientY-start[1];
      if (Math.abs(dx) > Math.max(45, 1.6*Math.abs(dy))) display(index + (dx<0 ? 1 : -1));
      start = null;
    },{passive:true});
    display(0);
    const input = $('#query'), tiles=all('[data-theme]'), controls=all('[data-category-filter]');
    let category = '';
    const normalize = value => value.normalize('NFKC').toLowerCase().trim();
    filter = function() {
      const words = normalize(input.value).split(/\s+/);
      let count = 0;
      for (const card of tiles) {
        const relevant = category === 'saved' ? saved.has(card.dataset.theme) :
                         !category || category === card.dataset.category;
        const haystack = normalize(card.dataset.keywords);
        card.hidden = !relevant || !words.every(w => haystack.includes(w));
        if (!card.hidden) count++;
      }
      $('#count').textContent = count;
      const empty = $('.empty'), noSaves = category === 'saved' && !tiles.some(t => saved.has(t.dataset.theme));
      empty.hidden = count !== 0;
      $('h3',empty).textContent = noSaves ? '还没有收藏' : '没有找到主题';
      $('p',empty).textContent = noSaves ? '点封面右上角的书签，在这台设备上收藏喜欢的桌面。' : '试试换个关键词或分类。';
      controls.forEach(btn => selected(btn,btn.dataset.categoryFilter === category));
    };
    for (const control of controls) control.onclick = () => { category=control.dataset.categoryFilter; filter(); };
    input.addEventListener('input',filter);
    $('.reset').onclick = () => { category=''; input.value=''; filter(); controls[0].focus(); };
    document.addEventListener('keydown', e => {
      if (e.key === '/' && e.target !== input && !e.ctrlKey && !e.metaKey && !e.altKey && !e.isComposing) {
        e.preventDefault(); input.focus();
      }
    });
  }
  if ($('.catalogue')) catalogue();
  refresh();
function preview() {
    const data = JSON.parse($('#preview-data').textContent);
    const stage = $('#stage'), modal = $('#lightbox'), image = $('.screen'), video = $('video',stage);
    const targets = $('.targets'), error = $('.media-fail'), times = $('.phase-group',stage);
    const expand = $('.expand'), shrink = $('.shrink'), hint = $('.hint');
    const modes = all('[data-view]'), phases = all('[data-phase]',times);
    const params = new URL(location.href).searchParams;
    let phase = data.phases.includes(params.get('phase')) ? params.get('phase') : data.phase;
    let mode = data.modes.includes(params.get('view')) ? params.get('view') : data.modes[0];
    const isVideo = () => mode === 'lock' || mode === 'unlock';
    const jump = (to) => {
      if (data.modes.includes(to)) mode = to;
      else if (data.phases.includes(to)) phase = to;
      else if (to === 'light') phase = data.phases[(data.phases.indexOf(phase)+1) % data.phases.length];
      else return;
      draw(true);
    };
    const saveURL = () => {
      const url=new URL(location.href);
      if (phase === data.phase) url.searchParams.delete('phase');
      else url.searchParams.set('phase',phase);
      if (mode === data.modes[0]) url.searchParams.delete('view');
      else url.searchParams.set('view',mode);
      if (url.href!==location.href && location.protocol!=='file:') history.replaceState(null,'',url);
    };
    const loadFailure = () => { error.hidden=false; targets.replaceChildren(); };
    video.addEventListener('error',()=>{if(isVideo() && video.getAttribute('src'))loadFailure();});
    image.addEventListener('error',()=>{if(!isVideo())loadFailure();});
    function draw(userAction) {
      saveURL();
      const moving=isVideo();
      const independent=mode==='google' || moving;
      times.hidden=independent;
      $('.video-tag').hidden=!independent;
      $('.video-tag').textContent=moving ? '无声视频预览' : '独立的新标签页';
      phaseButtons(times,phase);
      modes.forEach(el=>selected(el,mode===el.dataset.view));
      targets.replaceChildren();
      image.hidden=moving;
      video.hidden=!moving;
      error.hidden=true;
      const detail = data.labels[mode] + ' · ' + data.time[phase];
      if(moving) {
        const src = '../videos/'+(data.videoSource || data.slug)+'-'+mode+'.mp4';
        if(video.getAttribute('src')!==src || video.error) {
          video.src=src;
          video.preload='metadata';
          video.loop=mode==='lock';
          video.muted=true;
          video.setAttribute('aria-label',data.labels[mode]+' · 无声预览');
          video.load();
        }
        if (userAction) video.play().catch(()=>{ /* Native controls stay available. */ });
        hint.textContent=mode==='lock' ? '锁屏片段会循环播放。下载包保留适用于 Mac 的原画视频。' : '这段画面在系统验证通过后播放一次。';
        return;
      }
      if(video.getAttribute('src')){
        video.pause(); video.removeAttribute('src'); video.load();
      }
      let file=mode==='art' ? phase : mode;
      const frame=data.controls[phase+'-'+mode];
      if (mode==='finder' && phase==='night') file='finder-night';
      if (frame) file=frame[0];
      const src='../images/'+data.slug+'/'+file+'.webp';
      if(image.getAttribute('src')!==src || (image.complete && image.naturalWidth===0)) image.src=src;
      image.alt=$('h1').textContent+' · '+(independent ? data.labels[mode] : detail);
      hint.textContent=mode==='google'?'Chrome 新标签页实测画面。初次使用需连接景匣的 Google 扩展。':
        mode==='finder'?'访达窗口的浅色和深色背景，文件仍留在原处。':data.caption;
      if (!frame) return;
      // Native AppKit hit regions, captured at 1440 × 810 in top-left coordinates.
      for (const [action,x,y,w,h] of frame[1]) {
        if (action!=='light' && action!=='swap' && !data.modes.includes(action) && !data.phases.includes(action)) continue;
        const btn=document.createElement('button');
        btn.type='button'; btn.tabIndex=-1;
        const previous=action==='swap' && x<55;
        btn.title=action==='swap' ? (previous?'上一套主题':'下一套主题') :
                  action==='light' ? '切换时段' : data.labels[action] || data.time[action];
        btn.setAttribute('aria-label',btn.title);
        btn.dataset.action=action;
        Object.assign(btn.style,{left:x/14.4+'%',top:y/8.1+'%',width:w/14.4+'%',height:h/8.1+'%'});
        btn.onclick=() => {
          if (action==='swap') location.href='../'+(previous?data.prev:data.next)+'/';
          else jump(action);
        };
        targets.append(btn);
      }
      if(image.complete && !image.naturalWidth)loadFailure();
    }
    for(const el of phases) el.onclick=()=>jump(el.dataset.phase);
    for(const el of modes) el.onclick=()=>jump(el.dataset.view);
    $('.retry').onclick=()=>draw(true);
    function movePreview(parent) {
      const playing=!video.paused;
      parent.append(stage);
      if (playing) video.play().catch(()=>{});
    }
    expand.onclick=()=>{
      movePreview(modal);
      modal.showModal();
      shrink.focus({preventScroll:true});
    };
    shrink.onclick=()=>modal.close();
    modal.addEventListener('click',e=>{ if(e.target===modal)modal.close(); });
    modal.addEventListener('close',()=>{
      movePreview($('#inline-stage'));
      expand.focus({preventScroll:true});
    });
    document.addEventListener('keydown',e=>{
      if(e.defaultPrevented || e.repeat || e.metaKey || e.altKey || e.ctrlKey || e.isComposing || e.target===video)return;
      const key=e.key.toLowerCase();
      if (key==='escape' && modal.open) return;
      const move={b:'inventory',m:'atlas',escape:mode==='scene'?'menu':data.modes[0]}[key];
      if (data.modes.includes(move)) { e.preventDefault();jump(move); }
      if (times.hidden || !['arrowleft','arrowright'].includes(key)) return;
      e.preventDefault();
      jump(data.phases[(data.phases.indexOf(phase)+(key==='arrowright'?1:-1)+data.phases.length)%data.phases.length]);
    });
    window.addEventListener('pagehide',()=>video.pause());
    draw(false);
  }
  if ($('#preview-data')) preview();
})();
