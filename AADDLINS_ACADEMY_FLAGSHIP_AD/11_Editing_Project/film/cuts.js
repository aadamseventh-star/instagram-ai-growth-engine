// Edit decision lists. s = scene, d = duration (s), o = start offset inside the scene, k = playback speed.
// vo: [line id, start time]. Line ids are defined in ../audio/lines.json
export const CUTS = {
  A60: { scenes: [
    {s:'hook',d:5.6},{s:'lone',d:2.2},{s:'bus',d:2.5},{s:'kitchen',d:2.3},{s:'papers',d:3.7},{s:'turn',d:4.5},{s:'wake',d:2.4},
    {s:'demo',d:9.2},{s:'relay',d:4.9},{s:'morning',d:4.3},{s:'dawn',d:5.2},{s:'logo',d:13.2}],
    vo:[['L1',1.1],['L2',8.0],['L3',17.5],['L4',23.3],['L5',32.8],['L6',38.2],['L7',48.3],['L8',50.4],['L9',52.6],['L10',55.0]] },
  D80: { scenes: [
    {s:'hook',d:6.2},{s:'lone',d:4.0},{s:'bus',d:2.2},{s:'kitchen',d:2.8},{s:'windows',d:4.2},{s:'hook',d:3.0,o:3.6,k:.7},{s:'papers',d:4.5,k:.85},{s:'turn',d:6.1},{s:'wake',d:3.0},
    {s:'demo',d:9.6},{s:'relay',d:5.4},{s:'morning',d:6.4},{s:'dawn',d:7.4},{s:'logo',d:15.2}],
    vo:[['L1',1.3],['L11',10.4],['L2',19.5],['L3',28.6],['L4',36.1],['L5',46.4],['L6',51.6],['L7',66.2],['L8',68.4],['L9',70.5],['L10',73.2]] },
  C30: { scenes: [
    {s:'hook',d:3.0,o:0.35,k:1.55},{s:'papers',d:1.6,k:1.6},{s:'turn',d:2.6,o:.3,k:1.75},{s:'demo',d:9.2},{s:'relay',d:4.4},{s:'logo',d:9.2,o:0.2}],
    vo:[['L1',0.25],['L3',4.5],['L4',7.3],['L5',16.7],['L7',21.6],['L8',23.4],['L9',25.3],['L10',27.2]] },
  P15: { scenes: [
    {s:'turn',d:2.4,o:1.8,k:1.15},{s:'demo',d:5.4,k:1.65},{s:'logo',d:7.2,o:0.3}],
    vo:[['L3',0.2],['L4a',2.45],['L7',8.2],['L8',9.9],['L9',11.6]] },
  P6: { scenes: [{s:'turn',d:1.5,o:2.3,k:1.5},{s:'logo',d:4.5,o:0.55,k:1.15}], vo:[['L8',1.6],['L9',3.4]] },
  // transparent logo sting
  LOGO: { scenes:[{s:'logo',d:5}], vo:[['L8',2.0],['L9',2.9]] },
  E60: { lang:'en', scenes: [
    {s:'hook',d:5.6},{s:'lone',d:2.0},{s:'bus',d:2.4},{s:'kitchen',d:2.2},{s:'papers',d:2.9},{s:'turn',d:4.0},{s:'wake',d:2.4},
    {s:'demo',d:9.2},{s:'relay',d:4.9},{s:'morning',d:4.2},{s:'dawn',d:4.6},{s:'logo',d:11.6}],
    vo:[['E1',1.1],['E2',7.7],['E3',16.0],['E4',21.7],['E5',31.55],['E6',36.2],['E7',45.4],['E8',47.6],['E9',52.2]] },
};
export const total = c => CUTS[c].scenes.reduce((a, b) => a + b.d, 0);
