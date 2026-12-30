import { SHOTS, DURATION } from './film.js';
import { finishFrame, BG0 } from './stick.js';
const cv = document.getElementById('c'), c = cv.getContext('2d', { willReadFrequently: true });
window.DURATION = DURATION; window.bufferSize = [1080, 1920];
window.renderAt = t => { let i = SHOTS.length - 1; while (i > 0 && t < SHOTS[i][0]) i--; c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.fillStyle = BG0; c.fillRect(0, 0, 1080, 1920); c.save(); SHOTS[i][1](c, t - SHOTS[i][0], t); c.restore(); finishFrame(c, t); return i; };
window.ready = Promise.all([document.fonts.load('800 80px Cap', 'A1')]).then(() => true);
