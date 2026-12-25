/* Draws one finished picture on a canvas from plain data, so its words can be changed in
   the report and the picture downloaded again. Every slide has the same shape: a small
   label on top, one piece of art, a headline, a line under it, an address, a footer. */
const Slides = (() => {
  const SIZE = { '3:4': [1080, 1440], '4:5': [1080, 1350], '9:16': [1080, 1920], '1:1': [1080, 1080], '16:9': [1600, 900], tall: [1200, 0] };
  const FONT = 'SlideSans, Inter, -apple-system, "Helvetica Neue", "PingFang SC", "Noto Sans CJK SC", Arial, sans-serif';
  const cache = {};
  const image = (src) => src ? (cache[src] ||= new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => ok(null); i.src = src; })) : Promise.resolve(null);
  const lum = (hex) => { const n = parseInt(String(hex).replace('#', '').replace(/^(.)(.)(.)$/, '$1$1$2$2$3$3'), 16); return (0.299 * (n >> 16) + 0.587 * ((n >> 8) & 255) + 0.114 * (n & 255)) / 255; };

  async function draw(canvas, deck, index, images) {
    const plain = deck.look === 'plain';
    const s = deck.slides[index], b = deck.brand || {}, pic = (k) => image((images || {})[k] || k);
    const hot = b.hot || '#FFE45C', paper = b.paper || '#F4F4EE', ink = b.ink || '#111111';
    const last = index === deck.slides.length - 1;
    const bg = plain && !s.bg ? b.paper || '#FFFFFF' : s.bg === 'hot' ? hot : s.bg === 'dark' ? ink : s.bg === 'paper' ? paper : s.bg || (index === 0 || last ? hot : paper);
    const fg = lum(bg) > 0.5 ? ink : '#FFFFFF', soft = lum(bg) > 0.5 ? 'rgba(0,0,0,.62)' : 'rgba(255,255,255,.72)';
    let [W, H] = SIZE[deck.size] || SIZE['3:4'], photo = null;
    const c = canvas.getContext('2d'), M = Math.round(W * 0.067), IN = W - M * 2;
    const font = (size, weight = 800) => `${weight} ${size}px ${FONT}`;
    const words = (t) => String(t).split(/(\s+|(?<=[\u3000-\u9fff\uff00-\uffef])|(?=[\u3400-\u9fff]))/).filter((x) => x);
    const lines = (t, w) => String(t || '').split('\n').flatMap((para) => { const out = []; let line = ''; for (const x of words(para)) { if (c.measureText(line + x).width > w && line.trim()) { out.push(line.trimEnd()); line = x.trimStart(); } else line += x; } out.push(line.trimEnd()); return out; });
    const fit = (t, w, max, min, rows, weight) => { let size = max; for (; size > min; size -= 2) { c.font = font(size, weight); const l = lines(t, w); if (l.length <= rows && l.every((x) => c.measureText(x).width <= w)) break; } c.font = font(size, weight); return { size, rows: lines(t, w) }; };
    const text = (rows, x, y, size, gap, align = 'left') => { c.textAlign = align; rows.forEach((r, i) => c.fillText(r, x, y + size * 0.82 + i * size * gap)); return y + rows.length * size * gap; };
    const box = (x, y, w, h, r) => { c.beginPath(); c.roundRect(x, y, w, h, r); };
    const pill = (t, x, y, color, align = 'left') => { c.font = font(34, 700); const w = c.measureText(t).width + 44, left = align === 'center' ? x - w / 2 : x; c.fillStyle = color; box(left, y, w, 60, 14); c.fill(); c.fillStyle = lum(color) > 0.5 ? ink : '#fff'; c.textAlign = 'left'; c.fillText(t, left + 22, y + 42); };

    if (deck.size === 'tall') { // a table for X: as tall as its rows
      canvas.width = W; canvas.height = 10; c.font = font(60);
      const head = fit(s.head, IN, 64, 40, 3), rows = (s.art.rows || []).map(([l, t, u]) => { const a = fit(l, W * 0.27, 36, 24, 4, 800); const p = fit(t, W * 0.56, 34, 26, 5, 700); const q = u ? fit(u, W * 0.56, 30, 24, 6, 500) : { size: 0, rows: [] }; return { a, p, q, h: Math.max(a.rows.length * a.size * 1.2, p.rows.length * p.size * 1.3 + (u ? 10 + q.rows.length * q.size * 1.35 : 0)) + 52 }; });
      H = Math.round(M + head.rows.length * head.size * 1.1 + 40 + rows.reduce((n, r) => n + r.h, 0) + 110); canvas.height = H;
      c.fillStyle = bg; c.fillRect(0, 0, W, H); c.fillStyle = fg; c.font = font(head.size); let y = text(head.rows, M, M, head.size, 1.1) + 40;
      rows.forEach((r) => { c.fillStyle = lum(bg) > 0.5 ? 'rgba(0,0,0,.14)' : 'rgba(255,255,255,.2)'; c.fillRect(M, y, IN, 2); c.fillStyle = fg; c.font = font(r.a.size); text(r.a.rows, M, y + 26, r.a.size, 1.2); const x = M + W * 0.31; c.font = font(r.p.size, 700); let z = text(r.p.rows, x, y + 26, r.p.size, 1.3); c.fillStyle = soft; c.font = font(r.q.size, 500); text(r.q.rows, x, z + 10, r.q.size, 1.35); y += r.h; });
      await foot(); return;
    }
    if (deck.look === 'story') return story();
    canvas.width = W; canvas.height = H; c.fillStyle = bg; c.fillRect(0, 0, W, H);
    const art = s.art || { kind: 'none' }; if (art.kind === 'photo' || s.back) photo = await pic(s.back || art.src);
    if (photo) { const k = Math.max(W / photo.width, H / photo.height); c.drawImage(photo, (W - photo.width * k) / 2, (H - photo.height * k) / 2, photo.width * k, photo.height * k); if (plain) return ['list', 'card'].includes(art.kind) ? sheet() : labels(); const g = c.createLinearGradient(0, H * 0.35, 0, H); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, 'rgba(0,0,0,.82)'); c.fillStyle = g; c.fillRect(0, 0, W, H); }
    const main = photo ? '#fff' : fg, dim = photo ? 'rgba(255,255,255,.85)' : soft;
    c.fillStyle = main; c.font = font(27, 700); c.textAlign = 'left'; c.fillText(plain ? '' : String(s.top || '').toUpperCase(), M, M + 22);
    if (deck.slides.length > 1 && !plain) { c.textAlign = 'right'; c.fillText(`${index + 1}/${deck.slides.length}`, W - M, M + 22); }

    const alone = art.kind === 'none', bottom = H - M - 60;
    const head = fit(s.head, IN, plain ? (alone ? 84 : 66) : alone ? 128 : 92, plain ? 44 : 52, alone ? 7 : 3, plain ? 700 : 800), sub = fit(s.sub, IN, plain ? 44 : 38, 30, plain ? 9 : 5, 500);
    if (!s.sub) sub.rows = []; if (!s.head) head.rows = [];
    const high = head.rows.length * head.size * 1.04 + (sub.rows.length ? 26 + sub.rows.length * sub.size * 1.32 : 0) + (s.link ? 62 : 0);
    const topY = alone ? Math.max(H * 0.2, (H - high) / 2 - 40) : plain ? M + 20 : Math.min(H * 0.6, bottom - high - 30);
    let y = topY; c.fillStyle = main; c.font = font(head.size, plain ? 700 : 800); y = text(head.rows, M, y, head.size, plain ? 1.16 : 1.04) + 26;
    if (sub.rows.length) { c.fillStyle = dim; c.font = font(sub.size, 500); y = text(sub.rows, M, y, sub.size, 1.32) + 14; }
    if (s.link) { c.fillStyle = main; const l = fit(s.link, IN, 42, 28, 1, 800); y = text(l.rows, M, y, l.size, 1.2) + 14; }

    if (s.photos?.length && plain) { // small snapshots in a row under the title
      const n = s.photos.length, w = (IN - 16 * (n - 1)) / n, h = Math.min(w * 0.72, H * 0.2); y += 14;
      for (let k = 0; k < n; k++) { const im = await pic(s.photos[k]); if (!im) continue; const z = Math.max(w / im.width, h / im.height), x0 = M + k * (w + 16); c.save(); box(x0, y, w, h, 10); c.clip(); c.drawImage(im, x0 + (w - im.width * z) / 2, y + (h - im.height * z) / 2, im.width * z, im.height * z); c.restore(); }
      y += h + 10; c.fillStyle = fg;
    }
    const A = plain ? { x: M, y: y + 24, w: IN, h: bottom + 10 - (y + 24) } : { x: M, y: M + 70, w: IN, h: topY - 56 - (M + 70) }, mid = A.x + A.w / 2;
    c.fillStyle = fg;
    if (art.kind === 'number') {
      const n = fit(art.value, A.w, 330, 90, 1), extra = (art.label ? 56 : 0) + (art.tag ? 84 : 0); let t = A.y + (A.h - n.size * 0.86 - extra) / 2;
      text(n.rows, mid, t, n.size, 1, 'center'); t += n.size * (/[,;]/.test(art.value) ? 1.02 : 0.86) + 18;
      if (art.label) { const l = fit(art.label, A.w, 38, 26, 1, 700); text(l.rows, mid, t, l.size, 1.2, 'center'); t += 66; }
      if (art.tag) pill(art.tag, mid, t, bg === hot ? '#fff' : hot, 'center');
    } else if (art.kind === 'two') {
      const half = A.h / 2; [art.a, art.b].forEach((v, i) => { let t = A.y + i * half + (i ? 26 : 0); if (i) c.fillRect(A.x, A.y + half + 4, A.w, 4); c.font = font(40, 700); c.fillText(v.label || '', A.x, t + 34); const n = fit(v.value, A.w, Math.min(210, half * 0.56), 70, 1); text(n.rows, A.x, t + 54, n.size, 1); if (v.unit) { c.font = font(36, 600); c.textAlign = 'left'; c.fillText(v.unit, A.x + c.measureText('').width, t + 54 + n.size * (/[,;]/.test(v.value) ? 1.0 : 0.86) + 40); } });
    } else if (art.kind === 'shot') {
      const im = await pic(art.src); if (im && (plain || im.height > im.width * 1.25)) { const k = Math.min(A.w / im.width, A.h / im.height), w = im.width * k, h = im.height * k, x0 = A.x + (A.w - w) / 2, y0 = A.y + (A.h - h) / 2; c.save(); box(x0, y0, w, h, 24); c.clip(); c.drawImage(im, x0, y0, w, h); c.restore(); if (!plain) { c.strokeStyle = ink; c.lineWidth = 4; box(x0, y0, w, h, 24); c.stroke(); } } else if (im) { const h = Math.min(A.h, A.w * im.height / im.width), k = A.w / im.width, y0 = A.y + (A.h - h) / 2; c.save(); c.shadowColor = 'rgba(0,0,0,.18)'; c.shadowBlur = 40; c.shadowOffsetY = 14; c.fillStyle = '#fff'; box(A.x, y0, A.w, h, 26); c.fill(); c.restore(); c.save(); box(A.x, y0, A.w, h, 26); c.clip(); c.drawImage(im, 0, 0, im.width, h / k, A.x, y0, A.w, h); c.restore(); c.strokeStyle = ink; c.lineWidth = 5; box(A.x, y0, A.w, h, 26); c.stroke(); }
    } else if (art.kind === 'picture') {
      const im = await pic(art.src); if (im) { const k = Math.min(A.w / im.width, A.h / im.height), w = im.width * k, h = im.height * k; const x0 = A.x + (A.w - w) / 2, y0 = A.y + (A.h - h) / 2; c.save(); box(x0, y0, w, h, 22); c.clip(); c.drawImage(im, x0, y0, w, h); c.restore(); }
    } else if (art.kind === 'bars') {
      const v = art.items || [], max = Math.max(...v.map((i) => +i[1] || 0), 1), few = v.length <= 7, gap = few ? 26 : 8, w = (A.w - gap * (v.length - 1)) / v.length, floor = A.y + A.h - 56, room = A.h - 56 - 66, hotSet = new Set(art.hot || [v.length - 1]);
      v.forEach(([label, value, show], i) => { const h = Math.max((+value || 0) / max * room, 5), x = A.x + i * (w + gap); c.fillStyle = hotSet.has(i) ? (bg === hot ? ink : b.accent || (lum(hot) > 0.85 ? ink : hot)) : bg === hot ? 'rgba(0,0,0,.24)' : few ? ink : 'rgba(0,0,0,.2)'; box(x, floor - h, w, h, [Math.min(16, w / 4), Math.min(16, w / 4), 0, 0]); c.fill(); c.fillStyle = fg; const cx = Math.min(Math.max(x + w / 2, A.x + 60), A.x + A.w - 60); if (show) { const f = fit(show, few ? w + gap : 260, 42, 22, 1); text(f.rows, cx, floor - h - 54, f.size, 1, 'center'); } if (label) { const f = fit(label, few ? w + gap - 6 : 200, 30, 18, 1, 700); text(f.rows, cx, floor + 16, f.size, 1, 'center'); } });
      c.fillStyle = fg; c.fillRect(A.x, floor, A.w, 4);
    } else if (art.kind === 'card' || art.kind === 'list') {
      const items = art.kind === 'card' ? (art.lines || []).map((l) => [l]) : (art.items || []), pad = plain ? 0 : 48, numbered = art.kind === 'list', w = A.w - pad * 2 - (numbered ? 70 : 0); let size = 54, laid, h;
      for (; size > 26; size -= 2) { laid = items.map(([t, d]) => { c.font = font(size, 800); const a = lines(t, w); c.font = font(size * 0.68, 500); return [a, d ? lines(d, w) : []]; }); h = laid.reduce((n, [a, d]) => n + a.length * size * 1.18 + d.length * size * 0.9 + size * 0.5, 0) - size * 0.5 + pad * 2 + (art.tag ? 90 : 0); if (h <= A.h) break; }
      const y0 = plain ? A.y : A.y + (A.h - h) / 2; c.fillStyle = lum(bg) > 0.5 ? '#fff' : 'rgba(255,255,255,.12)'; box(A.x, y0, A.w, h, 30); c.fill(); let t = y0 + pad;
      laid.forEach(([a, d], i) => { c.fillStyle = fg; c.font = font(size, 800); if (numbered) { c.textAlign = 'left'; c.fillText(String(i + 1), A.x + pad, t + size * 0.82); } const x = A.x + pad + (numbered ? 70 : 0); t = text(a, x, t, size, 1.18); c.fillStyle = soft; c.font = font(size * 0.68, 500); t = text(d, x, t, size * 0.68, 1.32) + size * 0.5; });
      if (art.tag) pill(art.tag, A.x + pad, t, hot);
    }
    await foot();
    function labels() { // words on a snapshot the way people write them in the app: black on white strips, in the middle
      const h1 = fit(s.head, IN - 80, 76, 44, 5, 700), h2 = s.sub ? fit(s.sub, IN - 80, 46, 30, 6, 600) : { rows: [], size: 0 };
      let t = H * 0.44 - (h1.rows.length * h1.size * 1.42 + h2.rows.length * h2.size * 1.5) / 2;
      [h1, h2].forEach((b, k) => { c.font = font(b.size, k ? 600 : 700); c.textAlign = 'center'; b.rows.forEach((row) => { if (!row) { t += b.size * 0.6; return; } const w = c.measureText(row).width + b.size * 0.8, h = b.size * 1.42; c.fillStyle = '#fff'; box((W - w) / 2, t, w, h, b.size * 0.24); c.fill(); c.fillStyle = '#111'; c.fillText(row, W / 2, t + b.size * 1.05); t += h - 1; }); t += 22; });
      if (s.link) { const l = fit(s.link, IN - 80, 46, 30, 1, 700), w = c.measureText(l.rows[0]).width + 40; c.fillStyle = '#fff'; box((W - w) / 2, t, w, l.size * 1.5, 12); c.fill(); c.fillStyle = '#111'; c.textAlign = 'center'; c.fillText(l.rows[0], W / 2, t + l.size * 1.08); }
    }
    function sheet() { // a white card with the list on it, over the snapshot
      const serif = deck.type === 'serif' ? 'Georgia, "Times New Roman", serif' : FONT, w = W * 0.8, pad = 56, IW = w - pad * 2, items = art.kind === 'card' ? (art.lines || []).map((l) => [l]) : art.items || [], mark = art.kind === 'list'; let size = 46, laid, h, title;
      for (; size > 24; size -= 2) { c.font = `700 ${Math.round(size * 1.5)}px ${serif}`; title = lines(s.head, IW); laid = items.map(([t, d]) => { c.font = font(size, 600); const a = lines(t, IW - (mark ? 62 : 0)); c.font = font(size * 0.74, 500); return [a, d ? lines(d, IW - (mark ? 62 : 0)) : []]; }); h = pad * 2 + (s.top ? 44 : 0) + (s.head ? title.length * size * 1.5 * 1.16 + 26 : 0) + laid.reduce((n, [a, d]) => n + a.length * size * 1.28 + d.length * size * 0.98 + size * 0.42, 0) + (s.sub ? 60 : 0) + (s.link ? 60 : 0); if (h <= H * 0.78) break; }
      const x = (W - w) / 2, y0 = (H - h) / 2; c.save(); c.shadowColor = 'rgba(0,0,0,.22)'; c.shadowBlur = 50; c.fillStyle = 'rgba(255,255,255,.95)'; box(x, y0, w, h, 34); c.fill(); c.restore();
      let t = y0 + pad; c.textAlign = 'left'; if (s.top) { c.fillStyle = b.accent || '#777'; c.font = font(24, 700); c.fillText(String(s.top).toUpperCase(), x + pad, t + 20); t += 44; }
      if (s.head) { c.fillStyle = '#151515'; c.font = `700 ${Math.round(size * 1.5)}px ${serif}`; t = text(title, x + pad, t, size * 1.5, 1.16) + 26; }
      laid.forEach(([a, d]) => { const left = x + pad + (mark ? 62 : 0); if (mark) { c.strokeStyle = '#b9b9b0'; c.lineWidth = 3; c.beginPath(); c.arc(x + pad + 18, t + size * 0.6, 16, 0, 7); c.stroke(); } c.fillStyle = '#151515'; c.font = font(size, 600); t = text(a, left, t, size, 1.28); if (d.length) { c.fillStyle = '#6b6b66'; c.font = font(size * 0.74, 500); t = text(d, left, t, size * 0.74, 1.32); } t += size * 0.42; });
      if (s.sub) { c.fillStyle = '#6b6b66'; const q = fit(s.sub, IW, 32, 22, 1, 500); text(q.rows, x + pad, t + 8, q.size, 1.2); t += 60; }
      if (s.link) { c.fillStyle = '#151515'; const q = fit(s.link, IW, 36, 24, 1, 700); text(q.rows, x + pad, t + 4, q.size, 1.2); }
    }
    async function story() { // the picture fills the page and runs into black; big words under it, *these* in colour
      const art = s.art || { kind: 'none' }, accent = b.accent || '#FFD23F', full = s.back || (art.kind === 'photo' ? art.src : null), shot = ['shot', 'picture'].includes(art.kind) ? await pic(art.src) : null, big = await pic(full) || shot;
      canvas.width = W; canvas.height = H; c.fillStyle = '#0b0b0c'; c.fillRect(0, 0, W, H); c.imageSmoothingQuality = 'high';
      const cut = (t) => { let on = false; return String(t || '').split('\n').flatMap((row, k) => [...(k ? [['\n', false]] : []), ...row.split(/(\*)/).flatMap((x) => x === '*' ? (on = !on, []) : words(x).map((w) => [w, on]))]); };
      const wrap = (t, w) => { const out = [[]], units = []; let n = 0, open = false; for (const [x, on] of cut(t)) { if (!x.trim()) { units.push([[x, on]]); open = false; } else if (open && !/[\u3400-\u9fff]/.test(x)) units[units.length - 1].push([x, on]); else { units.push([[x, on]]); open = true; } } for (const u of units) { if (u[0][0] === '\n') { out.push([]); n = 0; continue; } const m = u.reduce((q, [x]) => q + c.measureText(x).width, 0), blank = !u[0][0].trim(); if (n + m > w && n && !blank) { out.push([]); n = 0; } if (!n && blank) continue; out[out.length - 1].push(...u); n += m; } return out; };
      const size = (t, max, min, rows, weight, w = IN) => { let z = max, l; for (; z >= min; z -= 2) { c.font = font(z, weight); l = wrap(t, w); if (l.length <= rows && l.every((r) => r.reduce((n, [x]) => n + c.measureText(x).width, 0) <= w)) break; } z = Math.max(z, min); c.font = font(z, weight); return { size: z, weight, rows: t ? wrap(t, w) : [] }; };
      const put = (f, x, y, gap, color = '#fff') => { c.font = font(f.size, f.weight); c.textAlign = 'left'; f.rows.forEach((r, i) => { let q = x; r.forEach(([t, on]) => { c.fillStyle = on ? accent : color; c.fillText(t, q, y + f.size * 0.82 + i * f.size * gap); q += c.measureText(t).width; }); }); return y + f.rows.length * f.size * gap; };
      const first = index === 0, items = art.kind === 'list' ? art.items || [] : [], head = size(s.head, first ? 104 : items.length ? 76 : 88, 46, first ? 5 : 4, 850), sub = size(s.sub, first ? 42 : 46, 32, 6, 560), notes = items.map(([t, d]) => [size(t, 50, 34, 2, 780, IN - 76), size(d, 38, 28, 3, 500, IN - 76)]);
      const high = head.rows.length * head.size * 1.06 + (sub.rows.length ? 24 + sub.rows.length * sub.size * 1.32 : 0) + notes.reduce((n, [t, d]) => n + 30 + t.rows.length * t.size * 1.14 + d.rows.length * d.size * 1.3, 0) + (s.link ? 74 : 0);
      const floor = H - M - (s.foot ?? deck.foot ? 48 : 8), top = Math.max(floor - high, M), [fx, fy] = s.at || [0.5, 0.35];
      const cover = (im, h) => { const k = Math.max(W / im.width, h / im.height) * Math.max(s.zoom || 1, 1), w = im.width * k, z = im.height * k, from = s.value ? 240 : 0, put_ = (want, least) => Math.min(Math.max(want, least), 0); c.drawImage(im, put_(W / 2 - w * fx, W - w), put_((from + top) / 2 - z * fy, h - z), w, z); };
      if (big && (items.length || (shot && !full) || (shot && full))) { // far away and dark, so that what stands on it can be read
        const t = document.createElement('canvas'); t.width = full ? 30 : 9; t.height = Math.round(t.width * H / W); const k = Math.max(t.width / big.width, t.height / big.height); t.getContext('2d').drawImage(big, (t.width - big.width * k) / 2, (t.height - big.height * k) / 2, big.width * k, big.height * k); c.drawImage(t, 0, 0, W, H); c.fillStyle = 'rgba(8,8,10,.66)'; c.fillRect(0, 0, W, H);
      } else if (big) { const h = first ? H : Math.min(Math.max(top + 150, H * 0.58), H); cover(big, h); const g = c.createLinearGradient(0, Math.max(top - 330, 0), 0, Math.min(top + 60, h)); g.addColorStop(0, 'rgba(11,11,12,0)'); g.addColorStop(1, first ? 'rgba(11,11,12,.86)' : 'rgba(11,11,12,1)'); c.fillStyle = g; c.fillRect(0, Math.max(top - 330, 0), W, H); }
      if (shot) { const room = top - 56 - M * 0.8, k = Math.min(IN / shot.width, room / shot.height), w = shot.width * k, h = shot.height * k, x = (W - w) / 2, y = M * 0.8 + (room - h) / 2; c.save(); c.shadowColor = 'rgba(0,0,0,.55)'; c.shadowBlur = 50; c.fillStyle = '#fff'; box(x, y, w, h, 26); c.fill(); c.restore(); c.save(); box(x, y, w, h, 26); c.clip(); c.drawImage(shot, x, y, w, h); c.restore(); }
      if (s.inset) { const im = await pic(s.inset); if (im) { const k = Math.min(270 / im.width, 270 / im.height), w = im.width * k, h = im.height * k, x = W - M - w, y = s.value ? M + 230 : M; c.save(); c.shadowColor = 'rgba(0,0,0,.5)'; c.shadowBlur = 30; box(x, y, w, h, 34); c.fillStyle = '#fff'; c.fill(); c.restore(); c.save(); box(x, y, w, h, 34); c.clip(); c.drawImage(im, x, y, w, h); c.restore(); } }
      if (s.value) { const v = size(s.value, 230, 90, 1, 900); c.save(); c.shadowColor = 'rgba(0,0,0,.65)'; c.shadowBlur = 34; const n = v.rows[0].reduce((q, [x]) => q + c.measureText(x).width, 0); put(v, (W - n) / 2, M * 0.8, 1); c.restore(); }
      let y = put(head, M, top, 1.06) + 24; if (sub.rows.length) y = put(sub, M, y, 1.32, 'rgba(255,255,255,.9)');
      notes.forEach(([t, d], i) => { y += 30; c.fillStyle = accent; c.font = font(50, 850); c.textAlign = 'left'; c.fillText(String(i + 1), M, y + 42); y = put(t, M + 76, y, 1.14); y = put(d, M + 76, y, 1.3, 'rgba(255,255,255,.78)'); });
      if (s.link) { const l = size(s.link, 46, 28, 1, 800); put(l, M, y + 22, 1, accent); }
      const note = s.foot ?? deck.foot; if (note) { const l = size(note, 26, 18, 1, 500); put(l, M, H - M - 12, 1, 'rgba(255,255,255,.66)'); }
      if (s.top) { c.font = font(27, 750); c.textAlign = 'left'; const w = c.measureText(String(s.top).toUpperCase()).width; c.fillStyle = 'rgba(0,0,0,.55)'; box(M - 16, M - 14, w + 32, 50, 12); c.fill(); c.fillStyle = '#fff'; c.fillText(String(s.top).toUpperCase(), M, M + 22); }
    }
    async function foot() {
      const y1 = H - M, color = photo ? '#fff' : fg, named = (last && !plain) || b.on === 'all', logo = named ? await pic(b.logo) : null; c.fillStyle = color; c.textAlign = 'left'; let x = M;
      if (logo) { const h = 34, w = logo.width / logo.height * h; c.drawImage(logo, x, y1 - 28, w, h); x += w + 12; }
      c.font = font(29, 700); if (named) c.fillText(b.name || '', x, y1);
      c.font = font(23, 500); c.textAlign = named ? 'center' : 'left'; c.globalAlpha = 0.72; c.fillText(s.foot ?? deck.foot ?? '', named ? W / 2 : M, y1); c.globalAlpha = 1;
      if (deck.slides.length > 1 && !last && !plain) { c.font = font(27, 700); c.textAlign = 'right'; c.fillText('swipe \u2192', W - M, y1); }
    }
  }
  return { draw, SIZE };
})();
