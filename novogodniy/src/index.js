// Циферблат «Новогодний» — Amazfit Active 2 (466×466), API 1, по образцу «Авиатора»/«Манометра».
// Гирлянда по краю (бегущие огни раз в секунду), цифры 5…60 системным шрифтом.
// Каждые 5 секунд на текущей отметке вместо цифры вспыхивает случайная новогодняя иконка (~1,5 с).
// Касание центра — следующий стиль стрелок (9 штук), выбор сохраняется в файле циферблата.
// Перед этим кодом build.py подставляет: HANDS, HAND_NAMES, ICONS, FRAMES, STATE_FILE.
const C = 233, R = 178, CAN = 96;
const FRAME_MS = 125;

let timeSensor = null, clockTimer = null, flashTimer = null;
let hourHand = null, minuteHand = null, garland = null, dateText = null;
let iconW = null, toastImg = null, toastText = null;
let aodHour = null, aodMinute = null;
const nums = [];
let style = 0, lastSec = -1, toastLeft = 0;
let flash = null;           // { k, name, frame }
const recent = [];
const WEEK = ['пн', 'вт', 'ср', 'чт', 'пт', 'сб', 'вс'];
const MONTH = ['янв', 'фев', 'мар', 'апр', 'мая', 'июн', 'июл', 'авг', 'сен', 'окт', 'ноя', 'дек'];

function sensor(id) { try { return hmSensor.createSensor(id); } catch (e) { return null; } }
function vis(w, on) { if (w) w.setProperty(hmUI.prop.VISIBLE, !!on); }
function setText(w, v) { if (w) w.setProperty(hmUI.prop.TEXT, String(v)); }
function rotate(w, angle) {
    if (!w) return;
    if (hmUI.prop.ANGLE !== undefined) w.setProperty(hmUI.prop.ANGLE, angle);
    else w.setProperty(hmUI.prop.MORE, { angle: angle });
}
function setSrc(w, src) {
    if (!w || w._src === src) return;
    w._src = src;
    if (hmUI.prop.SRC !== undefined) w.setProperty(hmUI.prop.SRC, src);
    else w.setProperty(hmUI.prop.MORE, { src: src });
}
function moveTo(w, x, y) {
    if (!w) return;
    if (hmUI.prop.X !== undefined) { w.setProperty(hmUI.prop.X, x); w.setProperty(hmUI.prop.Y, y); }
    else w.setProperty(hmUI.prop.MORE, { x: x, y: y, w: CAN, h: CAN });
}
function hand(src, level) {
    return hmUI.createWidget(hmUI.widget.IMG, {
        x: 0, y: 0, w: 466, h: 466, pos_x: 0, pos_y: 0, center_x: C, center_y: C,
        src: src, angle: 0, auto_scale: false, show_level: level
    });
}
function markXY(k) {                 // k = 0…11 → отметки 5, 10 … 60
    const a = (k + 1) * 30 * Math.PI / 180;
    return [Math.round(C + Math.sin(a) * R), Math.round(C - Math.cos(a) * R)];
}

// --- сохранение выбора стрелок (только ASCII) ---
function loadState() {
    try {
        const st = hmFS.stat(STATE_FILE);
        const size = st && st[0] ? st[0].size : 0;
        if (size > 0) {
            const buf = new ArrayBuffer(size);
            const fd = hmFS.open(STATE_FILE, hmFS.O_RDONLY); hmFS.read(fd, buf, 0, size); hmFS.close(fd);
            const u = new Uint8Array(buf); let s = '';
            for (let i = 0; i < u.length; i++) s += String.fromCharCode(u[i]);
            const p = s.split('|');
            if (p[0] === 'v1') style = Math.max(0, Math.min(HANDS.length - 1, parseInt(p[1], 10) || 0));
        }
    } catch (e) {}
}
function saveState() {
    try {
        const s = 'v1|' + style;
        const buf = new ArrayBuffer(s.length); const u = new Uint8Array(buf);
        for (let i = 0; i < s.length; i++) u[i] = s.charCodeAt(i) & 0xff;
        const fd = hmFS.open(STATE_FILE, hmFS.O_WRONLY | hmFS.O_CREAT | hmFS.O_TRUNC);
        hmFS.write(fd, buf, 0, s.length); hmFS.close(fd);
    } catch (e) {}
}

function applyStyle() {
    setSrc(hourHand, 'h_' + HANDS[style] + '.png');
    setSrc(minuteHand, 'm_' + HANDS[style] + '.png');
}
function nextStyle() {
    style = (style + 1) % HANDS.length;
    applyStyle(); saveState(); updateClock();
    setText(toastText, HAND_NAMES[style]);
    vis(toastImg, true); vis(toastText, true); toastLeft = 2;
}

// --- вспышка иконки на отметке ---
function pickIcon() {
    let pool = ICONS.filter(function (n) { return recent.indexOf(n) < 0; });
    if (!pool.length) pool = ICONS;
    const n = pool[Math.floor(Math.random() * pool.length) % pool.length];
    recent.push(n); if (recent.length > 6) recent.shift();
    return n;
}
function endFlash() {
    if (flashTimer) { timer.stopTimer(flashTimer); flashTimer = null; }
    if (flash) vis(nums[flash.k], true);
    vis(iconW, false); flash = null;
}
function flashStep() {
    if (!flash) return;
    flash.frame++;
    if (flash.frame >= FRAMES) { endFlash(); return; }
    setSrc(iconW, 'i_' + flash.name + '_' + flash.frame + '.png');
}
function startFlash(k) {
    endFlash();
    const xy = markXY(k);
    flash = { k: k, name: pickIcon(), frame: 0 };
    moveTo(iconW, xy[0] - CAN / 2, xy[1] - CAN / 2);
    setSrc(iconW, 'i_' + flash.name + '_0.png');
    vis(nums[k], false); vis(iconW, true);
    flashTimer = timer.createTimer(FRAME_MS, FRAME_MS, flashStep, {});
}

function updateClock() {
    const t = timeSensor;
    if (!t) return;
    const m = t.minute + t.second / 60;
    const ha = ((t.hour % 12) + m / 60) * 30, ma = m * 6;
    rotate(hourHand, ha); rotate(minuteHand, ma);
    rotate(aodHour, ha); rotate(aodMinute, t.minute * 6);
    const wd = WEEK[(((t.week || 1) - 1) % 7 + 7) % 7];
    setText(dateText, wd + ', ' + (t.day || 1) + ' ' + MONTH[((t.month || 1) - 1 + 12) % 12]);
}

function tick() {
    const t = timeSensor;
    if (!t) return;
    const s = t.second;
    if (s === lastSec) return;
    lastSec = s;
    updateClock();
    setSrc(garland, 'garl_' + (s % 4) + '.png');
    if (toastLeft > 0 && --toastLeft === 0) { vis(toastImg, false); vis(toastText, false); }
    if (s % 5 === 0) startFlash(s === 0 ? 11 : s / 5 - 1);
}
function start() { if (!clockTimer) clockTimer = timer.createTimer(0, 1000, tick, {}); }
function stop() {
    if (clockTimer) { timer.stopTimer(clockTimer); clockTimer = null; }
    endFlash();
}

WatchFace({
    init_view() {
        const N = hmUI.show_level.ONLY_NORMAL, A = hmUI.show_level.ONLY_AOD;
        timeSensor = sensor(hmSensor.id.TIME);
        loadState();

        hmUI.createWidget(hmUI.widget.IMG, { x: 0, y: 0, w: 466, h: 466, src: 'bg.png', show_level: N });
        garland = hmUI.createWidget(hmUI.widget.IMG, { x: 0, y: 0, w: 466, h: 466, src: 'garl_0.png', show_level: N });
        for (let k = 0; k < 12; k++) {
            const xy = markXY(k);
            nums.push(hmUI.createWidget(hmUI.widget.TEXT, {
                x: xy[0] - 30, y: xy[1] - 20, w: 60, h: 40, color: 0xcfd8e8, text_size: 28,
                align_h: hmUI.align.CENTER_H, align_v: hmUI.align.CENTER_V,
                text: String((k + 1) * 5), show_level: N | A
            }));
        }
        dateText = hmUI.createWidget(hmUI.widget.TEXT, {
            x: 133, y: 302, w: 200, h: 36, color: 0x9fb3d6, text_size: 24,
            align_h: hmUI.align.CENTER_H, align_v: hmUI.align.CENTER_V, text: '', show_level: N
        });
        iconW = hmUI.createWidget(hmUI.widget.IMG, { x: 0, y: 0, w: CAN, h: CAN, src: 'i_' + ICONS[0] + '_0.png', show_level: N });
        vis(iconW, false);

        hourHand = hand('h_' + HANDS[style] + '.png', N);
        minuteHand = hand('m_' + HANDS[style] + '.png', N);
        aodHour = hand('h_dauph.png', A);
        aodMinute = hand('m_dauph.png', A);

        toastImg = hmUI.createWidget(hmUI.widget.IMG, { x: 123, y: 262, w: 220, h: 36, src: 'toast.png', show_level: N });
        toastText = hmUI.createWidget(hmUI.widget.TEXT, {
            x: 123, y: 262, w: 220, h: 36, color: 0xebf0fa, text_size: 22,
            align_h: hmUI.align.CENTER_H, align_v: hmUI.align.CENTER_V, text: '', show_level: N
        });
        vis(toastImg, false); vis(toastText, false);

        // касание центра — следующий стиль стрелок (кнопка поверх всего)
        hmUI.createWidget(hmUI.widget.BUTTON, {
            x: 163, y: 163, w: 140, h: 140, text: '',
            normal_src: 'transparent.png', press_src: 'transparent.png',
            show_level: N, click_func: nextStyle
        });

        hmUI.createWidget(hmUI.widget.WIDGET_DELEGATE, {
            resume_call: function () {
                lastSec = -1; updateClock();
                if (hmSetting.getScreenType() == hmSetting.screen_type.AOD) stop(); else start();
            },
            pause_call: function () { stop(); }
        });
        if (timeSensor && timeSensor.addEventListener && timeSensor.event && timeSensor.event.MINUTEEND) {
            timeSensor.addEventListener(timeSensor.event.MINUTEEND, updateClock);
        }
        applyStyle();
        updateClock();
        start();
    },
    onInit() {},
    build() { this.init_view(); },
    onDestroy() { stop(); }
});
