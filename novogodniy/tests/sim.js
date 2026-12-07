// Проверка «Новогоднего» на заглушках API 1: виджеты, стрелки, вспышки иконок, смена стрелок и сохранение.
const fs = require('fs'); const path = require('path');
const names = JSON.parse(fs.readFileSync(path.join(__dirname, '../build/names.json'), 'utf8'));
const ws = []; const set = []; let file = '';
global.hmUI = { widget: { IMG: 'IMG', TEXT: 'TEXT', BUTTON: 'BUTTON', WIDGET_DELEGATE: 'DEL' },
  prop: { ANGLE: 'angle', TEXT: 'text', MORE: 'more', SRC: 'src', VISIBLE: 'visible', X: 'x', Y: 'y' },
  show_level: { ONLY_NORMAL: 1, ONLY_AOD: 2 }, align: { CENTER_H: 0, CENTER_V: 0 },
  createWidget(t, o) { const w = { t, o, vis: true, setProperty(k, v) { set.push([this, k, v]); if (k === 'visible') this.vis = v; if (k === 'src') this.src = v; if (k === 'x') this.x = v; if (k === 'angle') this.angle = v; } }; ws.push(w); return w; } };
const T = { hour: 23, minute: 55, second: 3, week: 1, day: 7, month: 12 };
global.hmSensor = { id: { TIME: 'T' }, createSensor() { return T; } };
const timers = new Map(); let tid = 0;
global.timer = { createTimer(d, p, cb) { const id = ++tid; timers.set(id, cb); if (d === 0) cb(); return id; }, stopTimer(id) { timers.delete(id); } };
global.hmSetting = { getScreenType: () => 0, screen_type: { AOD: 2 } };
global.hmFS = { O_RDONLY: 0, O_WRONLY: 1, O_CREAT: 2, O_TRUNC: 4,
  stat() { return file ? [{ size: file.length }, 0] : [null, -1]; }, open() { return 1; }, close() {},
  read(fd, buf) { const u = new Uint8Array(buf); for (let i = 0; i < file.length; i++) u[i] = file.charCodeAt(i); },
  write(fd, buf, o, n) { const u = new Uint8Array(buf); file = ''; for (let i = 0; i < n; i++) file += String.fromCharCode(u[i]); } };
let face; global.WatchFace = f => { face = f; };
const pre = `const HANDS=${JSON.stringify(names.hands)};const HAND_NAMES=${JSON.stringify(names.hand_names)};const ICONS=${JSON.stringify(names.icons)};const FRAMES=${names.frames};const STATE_FILE='s.txt';\n`;
const code = pre + fs.readFileSync(path.join(__dirname, '../src/index.js'), 'utf8');
const assets = new Set(fs.readdirSync(path.join(__dirname, '../assets')));
function run() { ws.length = 0; set.length = 0; timers.clear(); eval(code); face.build(); }
run();
const all = () => ws.flatMap(w => [w.o.src, w.o.normal_src]).concat(set.filter(x => x[1] === 'src').map(x => x[2])).filter(Boolean);
const hourW = ws.find(w => w.o.src && w.o.src.startsWith('h_') && w.o.show_level === 1);
const minW = ws.find(w => w.o.src && w.o.src.startsWith('m_') && w.o.show_level === 1);
if (Math.abs(hourW.angle - (11 * 30 + (55 + 3 / 60) / 2)) > 0.01) throw new Error('часовая ' + hourW.angle);
const date = set.filter(x => x[1] === 'text').map(x => x[2]); if (!date.includes('пн, 7 дек')) throw new Error('дата ' + date);
// идут секунды: 4 → 5 — на отметке 5 вспышка
const icon = ws.find(w => w.o.w === 96);
const nums = ws.filter(w => w.t === 'TEXT' && /^\d+$/.test(w.o.text));
const clock = [...timers.values()][0];
let flashes = 0, maxFrame = 0;
for (let s = 4; s <= 70; s++) {
  T.second = s % 60; clock();
  if (T.second % 5 === 0) {
    flashes++;
    const k = T.second === 0 ? 11 : T.second / 5 - 1;
    if (nums[k].vis !== false || !icon.vis) throw new Error('цифра не спрятана ' + T.second);
    // прокрутить кадры
    for (let f = 0; f < 20; f++) { const ft = [...timers.entries()].filter(([id]) => id !== 1); if (!ft.length) break; ft[0][1](); maxFrame = Math.max(maxFrame, +(icon.src || '').split('_').pop().split('.')[0] || 0); }
    if (icon.vis || nums[k].vis === false) throw new Error('вспышка не закончилась ' + T.second);
  }
}
for (const f of all()) if (!assets.has(f)) throw new Error('нет картинки ' + f);
// смена стрелок
const btn = ws.find(w => w.t === 'BUTTON');
const seen = [];
for (let i = 0; i < 9; i++) { btn.o.click_func(); seen.push(hourW.src); }
if (new Set(seen).size !== 9) throw new Error('стилей ' + new Set(seen).size);
btn.o.click_func(); btn.o.click_func();   // стиль 2
const saved = file;
face.onDestroy(); if (timers.size !== 0) throw new Error('таймеры не остановлены ' + timers.size);
run();
const h2 = ws.find(w => w.o.src && w.o.src.startsWith('h_') && w.o.show_level === 1);
if (h2.src !== 'h_' + names.hands[2] + '.png' && h2.o.src !== 'h_' + names.hands[2] + '.png') throw new Error('не запомнил стиль ' + h2.src + ' ' + saved);
console.log('виджетов', ws.length, 'вспышек', flashes, 'кадров до', maxFrame, 'сохранено', saved, 'OK');
