/**
 * Main JavaScript for Handybase
 */
(function () {
  'use strict';
  console.log('✓ Handybase initialized');

  document.addEventListener('DOMContentLoaded', function () {

    // ── 1. Swap broken Unsplash background with CSS gradient ──────────────
    var authWrap = document.querySelector('[style*="background-image"]');
    if (authWrap) {
      authWrap.removeAttribute('style');
      authWrap.classList.add('auth-scene');
    }

    // ── 2. Inject twinkling stars ─────────────────────────────────────────
    var starLayer = document.createElement('div');
    starLayer.className = 'star-layer';
    if (authWrap) {
      authWrap.insertBefore(starLayer, authWrap.firstChild);
      for (var i = 0; i < 65; i++) {
        var s = document.createElement('div');
        s.className = 'star';
        s.style.cssText = [
          'left:'               + (Math.random() * 100)       + '%',
          'top:'                + (Math.random() * 100)        + '%',
          'animation-duration:' + (2 + Math.random() * 3.5)   + 's',
          'animation-delay:-'   + (Math.random() * 6)         + 's',
        ].join(';');
        starLayer.appendChild(s);
      }
    }

    // ── 3. Inject cloud puffs ─────────────────────────────────────────────
    var cloudContainer = document.querySelector('.animate-clouds');
    if (cloudContainer) {
      var clouds = [
        { w: 520, h: 200, top:  5, delay:   0, dur: 44 },
        { w: 360, h: 145, top: 16, delay: -15, dur: 60 },
        { w: 620, h: 240, top:  1, delay: -28, dur: 52 },
        { w: 300, h: 118, top: 34, delay:  -7, dur: 67 },
        { w: 440, h: 172, top: 50, delay: -21, dur: 48 },
        { w: 500, h: 195, top: 66, delay: -37, dur: 74 },
        { w: 270, h: 105, top: 80, delay: -11, dur: 56 },
      ];
      clouds.forEach(function (c) {
        var el = document.createElement('div');
        el.className = 'cloud-puff';
        el.style.cssText = [
          'width:'              + c.w        + 'px',
          'height:'             + c.h        + 'px',
          'top:'                + c.top      + '%',
          'left:-'              + c.w        + 'px',
          'animation-duration:' + c.dur      + 's',
          'animation-delay:'    + c.delay    + 's',
        ].join(';');
        cloudContainer.appendChild(el);
      });
    }

    // ── 4. Inject rain drops ──────────────────────────────────────────────
    var rainContainer = document.querySelector('.animate-waterfall');
    if (rainContainer) {
      var COUNT = 90;
      var W = window.innerWidth;
      for (var j = 0; j < COUNT; j++) {
        var drop = document.createElement('div');
        drop.className = 'rain-drop';
        drop.style.cssText = [
          'left:'               + (Math.random() * (W + 100)) + 'px',
          'height:'             + (55 + Math.random() * 90)   + 'px',
          'animation-duration:' + (0.5 + Math.random() * 0.8) + 's',
          'animation-delay:-'   + (Math.random() * 4)         + 's',
        ].join(';');
        rainContainer.appendChild(drop);
      }
    }

    // ── 5. Build ground scene (tree + walking man) ────────────────────────
    if (authWrap) buildScene(authWrap);
  });


  /* ════════════════════════════════════════════════════════════
     buildScene — injects ground strip, trees, walking man
     ════════════════════════════════════════════════════════════ */
  function buildScene(wrap) {

    /* ── scene container ── */
    var scene = document.createElement('div');
    scene.className = 'scene-layer';
    wrap.appendChild(scene);

    /* ── ground ── */
    var ground = document.createElement('div');
    ground.className = 'ground';
    scene.appendChild(ground);

    /* ── trees ── */
    // Left tree — tall, large
    addTree(scene, { right: 'auto', left: '4%',  bottom: '46px', scale: 1.0 });
    // Right tree — slightly smaller
    addTree(scene, { right: '6%',   left: 'auto', bottom: '46px', scale: 0.78 });
    // Far-left smaller tree
    addTree(scene, { right: 'auto', left: '18%', bottom: '46px', scale: 0.55 });

    /* ── walking man with umbrella ── */
    addWalkingMan(scene);
  }


  /* ════════════════════════════════════════════════════════════
     addTree — SVG pine/rain tree
     ════════════════════════════════════════════════════════════ */
  function addTree(scene, opts) {
    var div = document.createElement('div');
    div.className = 'scene-tree';

    var sc = opts.scale || 1;
    var w  = Math.round(90  * sc);
    var h  = Math.round(160 * sc);

    // Position
    div.style.cssText = [
      'left:'   + (opts.left   || 'auto'),
      'right:'  + (opts.right  || 'auto'),
      'bottom:' + (opts.bottom || '46px'),
      'width:'  + w + 'px',
      'height:' + h + 'px',
    ].join(';');

    // SVG — layered triangles (pine silhouette) + trunk
    div.innerHTML = [
      '<svg width="' + w + '" height="' + h + '" viewBox="0 0 90 160" xmlns="http://www.w3.org/2000/svg">',

        /* trunk */
        '<rect x="39" y="130" width="12" height="30" rx="3" fill="#2d1a0e" opacity="0.9"/>',

        /* lower foliage */
        '<polygon points="45,20 5,130 85,130" fill="#0a3d1f" opacity="0.95"/>',
        /* mid foliage */
        '<polygon points="45,0 12,100 78,100"  fill="#0d5228" opacity="0.95"/>',
        /* top foliage */
        '<polygon points="45,-5 22,72 68,72"   fill="#10612f" opacity="0.95"/>',

        /* rain-wet sheen on leaves */
        '<polygon points="45,0 12,100 78,100"  fill="url(#sheen)" opacity="0.3"/>',
        '<defs>',
          '<linearGradient id="sheen" x1="0" y1="0" x2="0" y2="1">',
            '<stop offset="0%"   stop-color="rgba(160,230,255,0.5)"/>',
            '<stop offset="100%" stop-color="transparent"/>',
          '</linearGradient>',
        '</defs>',

      '</svg>',
    ].join('');

    scene.appendChild(div);
  }


  /* ════════════════════════════════════════════════════════════
     addWalkingMan — SVG figure with umbrella walking across
     ════════════════════════════════════════════════════════════ */
  function addWalkingMan(scene) {
    var duration = 18; // seconds to cross the screen

    /* wrapper that carries the horizontal walk animation */
    var man = document.createElement('div');
    man.className = 'walking-man';
    man.style.cssText = [
      'bottom:46px',
      'left:0',
      'animation-duration:' + duration + 's',
      'animation-delay:-' + (duration * 0.3) + 's',  // start mid-screen
    ].join(';');

    /* puddle splash under feet */
    var splash = document.createElement('div');
    splash.className = 'splash';
    splash.style.cssText = 'left:8px;bottom:-2px;';
    man.appendChild(splash);

    /* SVG figure — coordinate system: 0,0 top-left, 60 wide, 100 tall */
    man.innerHTML += [
      '<svg width="60" height="100" viewBox="0 0 60 100" xmlns="http://www.w3.org/2000/svg">',

        /* ── Umbrella ── */
        // handle
        '<line x1="30" y1="14" x2="30" y2="40" stroke="#c8a96a" stroke-width="2" stroke-linecap="round"/>',
        // curved handle tip
        '<path d="M30,40 Q24,48 24,44" fill="none" stroke="#c8a96a" stroke-width="2" stroke-linecap="round"/>',
        // canopy
        '<path d="M6,18 Q18,4 30,4 Q42,4 54,18 Q42,14 30,14 Q18,14 6,18 Z" fill="#1a6bb5"/>',
        // canopy ribs
        '<line x1="30" y1="4"  x2="6"  y2="18" stroke="rgba(255,255,255,0.25)" stroke-width="1"/>',
        '<line x1="30" y1="4"  x2="18" y2="15" stroke="rgba(255,255,255,0.25)" stroke-width="1"/>',
        '<line x1="30" y1="4"  x2="42" y2="15" stroke="rgba(255,255,255,0.25)" stroke-width="1"/>',
        '<line x1="30" y1="4"  x2="54" y2="18" stroke="rgba(255,255,255,0.25)" stroke-width="1"/>',
        // canopy drip edge
        '<path d="M6,18 Q18,22 30,20 Q42,22 54,18" fill="none" stroke="#145a9e" stroke-width="1.5"/>',

        /* ── Body group (bobs up/down) ── */
        '<g class="man-body">',

          /* head */
          '<circle cx="30" cy="46" r="7" fill="#f4c28a"/>',
          // rain hat brim
          '<ellipse cx="30" cy="40" rx="9" ry="3" fill="#1a3a5c"/>',
          '<rect x="23" y="36" width="14" height="5" rx="2" fill="#1a3a5c"/>',

          /* collar / coat body */
          '<rect x="22" y="53" width="16" height="22" rx="4" fill="#1e3a5c"/>',
          // coat lapels
          '<polygon points="30,53 22,58 26,53" fill="#16304e"/>',
          '<polygon points="30,53 38,58 34,53" fill="#16304e"/>',

          /* right arm holding umbrella (front) */
          '<g class="arm-front">',
            '<line x1="30" y1="58" x2="30" y2="74" stroke="#1e3a5c" stroke-width="5" stroke-linecap="round"/>',
          '</g>',

          /* left arm swinging (back) */
          '<g class="arm-back">',
            '<line x1="30" y1="58" x2="22" y2="72" stroke="#16304e" stroke-width="4" stroke-linecap="round"/>',
          '</g>',

          /* right leg (front) */
          '<g class="leg-front">',
            '<line x1="29" y1="75" x2="26" y2="92" stroke="#0f1f33" stroke-width="5" stroke-linecap="round"/>',
            /* boot */
            '<ellipse cx="25" cy="93" rx="6" ry="3" fill="#0a1520"/>',
          '</g>',

          /* left leg (back) */
          '<g class="leg-back">',
            '<line x1="31" y1="75" x2="34" y2="92" stroke="#0c1929" stroke-width="4" stroke-linecap="round"/>',
            '<ellipse cx="35" cy="93" rx="5" ry="2.5" fill="#07101a"/>',
          '</g>',

          /* rain-coat shine */
          '<rect x="24" y="55" width="4" height="16" rx="2" fill="rgba(255,255,255,0.08)"/>',

        '</g>',

      '</svg>',
    ].join('');

    scene.appendChild(man);
  }

})();