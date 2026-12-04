// Écran géant : file des annonces (logique pure, testée sous Node) et moteur de son (navigateur).
// Tous les sons sont synthétisés ici, mélodies originales : aucun fichier audio, aucun droit d'auteur.
'use strict';

const OBJECTIFS = ['tache', 'cerveau', 'palier', 'jalon'];

// Ne garde que les événements jamais vus. Premier appel ou serveur relancé (session différente) :
// on prend le point de départ sans rien rejouer, et sans rester muet ensuite.
function nouveaux(suivi, data) {
  const evts = (data && data.evenements) || [];
  const max = evts.reduce((m, e) => Math.max(m, e.id), 0);
  if (!suivi || suivi.session !== data.session) return { suivi: { session: data.session, vu: max }, lot: [] };
  const lot = evts.filter(e => e.id > suivi.vu).sort((a, b) => a.id - b.id);
  return { suivi: { session: suivi.session, vu: Math.max(suivi.vu, max) }, lot };
}

// Un lot = les nouveaux événements d'une même lecture : un seul son (le plus important),
// puis 4 voix au plus par importance décroissante, puis « … et N autres ».
function planifier(lot) {
  if (!lot.length) return { son: null, objectif: null, voix: [] };
  const tries = lot.map((e, i) => [e, i]).sort((a, b) => b[0].rang - a[0].rang || a[1] - b[1]).map(x => x[0]);
  const haut = tries[0];
  const voix = tries.slice(0, 4).map(e => ({ texte: e.texte, clip: e.clip || '' }));
  const reste = tries.length - 4;
  if (reste > 0) voix.push({ texte: reste === 1 ? '… et 1 autre' : `… et ${reste} autres`, clip: 'rafale' });
  return { son: haut.type, objectif: OBJECTIFS.includes(haut.type) ? haut : null, voix };
}

// Partitions : [note MIDI, début (s), durée (s), onde, volume].
const PARTITIONS = {
  case: [[88, 0, 0.08, 'triangle', 0.25]],
  push: [[83, 0, 0.5, 'sine', 0.3], [88, 0.12, 0.6, 'sine', 0.3]],
  fusion: [[45, 0, 2.6, 'sine', 0.45], [52, 0, 2.2, 'sine', 0.2], [57, 0.02, 1.6, 'sine', 0.12], [64, 0.03, 1.0, 'sine', 0.06]],
  tache: [[72, 0, 0.15, 'square', 0.1], [76, 0.12, 0.15, 'square', 0.1], [79, 0.24, 0.15, 'square', 0.1],
    [84, 0.36, 0.2, 'square', 0.1], [84, 0.6, 0.9, 'triangle', 0.18], [88, 0.6, 0.9, 'triangle', 0.14], [91, 0.6, 0.9, 'triangle', 0.12]],
  cerveau: [[74, 0, 0.15, 'square', 0.1], [78, 0.15, 0.15, 'square', 0.1], [81, 0.3, 0.15, 'square', 0.1],
    [86, 0.45, 0.45, 'square', 0.1], [83, 0.95, 0.15, 'square', 0.1], [86, 1.1, 0.15, 'square', 0.1], [88, 1.25, 0.3, 'square', 0.1],
    [74, 1.6, 1.3, 'sawtooth', 0.05], [78, 1.6, 1.3, 'sawtooth', 0.05], [81, 1.6, 1.3, 'sawtooth', 0.05], [86, 1.6, 1.3, 'triangle', 0.15],
    [50, 1.6, 1.3, 'triangle', 0.2]],
  palier: [[76, 0, 0.18, 'square', 0.1], [80, 0.18, 0.18, 'square', 0.1], [83, 0.36, 0.18, 'square', 0.1], [88, 0.54, 0.4, 'square', 0.1],
    [85, 1.0, 0.18, 'square', 0.1], [88, 1.18, 0.18, 'square', 0.1], [90, 1.36, 0.3, 'square', 0.1], [92, 1.7, 0.6, 'square', 0.1],
    [52, 0, 0.3, 'triangle', 0.2], [52, 0.54, 0.3, 'triangle', 0.2], [57, 1.0, 0.3, 'triangle', 0.2], [59, 1.36, 0.3, 'triangle', 0.2],
    [64, 2.4, 1.5, 'sawtooth', 0.05], [68, 2.4, 1.5, 'sawtooth', 0.05], [71, 2.4, 1.5, 'sawtooth', 0.05], [76, 2.4, 1.5, 'triangle', 0.16],
    [40, 2.4, 1.5, 'triangle', 0.22]],
  jalon: [[72, 0, 0.25, 'square', 0.1], [76, 0.25, 0.25, 'square', 0.1], [79, 0.5, 0.25, 'square', 0.1], [81, 0.75, 0.5, 'square', 0.1],
    [79, 1.25, 0.25, 'square', 0.1], [76, 1.5, 0.25, 'square', 0.1], [77, 1.75, 0.25, 'square', 0.1], [79, 2.0, 0.75, 'square', 0.1],
    [84, 2.75, 0.25, 'square', 0.1], [83, 3.0, 0.25, 'square', 0.1], [81, 3.25, 0.25, 'square', 0.1], [79, 3.5, 0.5, 'square', 0.1],
    [84, 4.0, 1.6, 'triangle', 0.18], [60, 4.0, 1.8, 'sawtooth', 0.05], [64, 4.0, 1.8, 'sawtooth', 0.05], [67, 4.0, 1.8, 'sawtooth', 0.05],
    [48, 0, 1, 'triangle', 0.2], [53, 1, 1, 'triangle', 0.2], [55, 2, 1, 'triangle', 0.2], [57, 3, 1, 'triangle', 0.2], [48, 4, 1.8, 'triangle', 0.22]],
};

// Un bandeau reste assez longtemps pour lire le détail, même si le clip est court.
const dureeBandeau = texte => Math.max(2500, 45 * texte.length);

const duree = partition => Math.max(...partition.map(([, t, d]) => t + d)) + 0.1;
const attendre = ms => new Promise(fin => setTimeout(fin, ms));

// Fiesta du 100 % : déroulé en secondes depuis le lancement. Intro (sirène), groove acide, montée, drop.
const FIESTA = { bpm: 140, intro: 2, mesuresA: 8, mesuresMontee: 2, mesuresDrop: 12 };
FIESTA.temps = 60 / FIESTA.bpm;
FIESTA.mesure = FIESTA.temps * 4;
FIESTA.montee = FIESTA.intro + FIESTA.mesuresA * FIESTA.mesure;
FIESTA.drop = FIESTA.montee + FIESTA.mesuresMontee * FIESTA.mesure;
FIESTA.fin = FIESTA.drop + FIESTA.mesuresDrop * FIESTA.mesure;
FIESTA.duree = FIESTA.fin + 2.5;

// Techno acide originale, tout synthétisé : grosse caisse, charleston, claps, basse acide à filtre résonant,
// montée avec roulement de caisse claire et souffle, puis drop avec accords et arpèges. Compressée, à fond.
function jouerTechno(ctx, moteur) {
  const comp = ctx.createDynamicsCompressor();
  comp.threshold.value = -12;
  comp.ratio.value = 8;
  comp.attack.value = 0.003;
  comp.release.value = 0.1;
  const sortie = ctx.createGain();
  sortie.gain.value = 1;
  comp.connect(sortie).connect(ctx.destination);
  moteur.fiestaSortie = sortie;
  const bruit = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
  const canal = bruit.getChannelData(0);
  for (let i = 0; i < canal.length; i++) canal[i] = Math.random() * 2 - 1;
  const hz = n => 440 * Math.pow(2, (n - 69) / 12);
  const env = (g, t, v, d) => { g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.001, t + d); };
  const tonalite = (n, t, d, onde, v, coupure) => {
    const o = ctx.createOscillator(); const g = ctx.createGain();
    o.type = onde; o.frequency.value = hz(n); env(g, t, v, d);
    let x = o.connect(g);
    if (coupure) { const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = coupure; f.Q.value = 6; x = x.connect(f); }
    x.connect(comp); o.start(t); o.stop(t + d + 0.02);
  };
  const souffle = (t, d, v, type, freq) => {
    const s = ctx.createBufferSource(); const f = ctx.createBiquadFilter(); const g = ctx.createGain();
    s.buffer = bruit; f.type = type; f.frequency.value = freq; env(g, t, v, d);
    s.connect(f).connect(g).connect(comp); s.start(t); s.stop(t + d + 0.02);
  };
  const kick = (t, v = 1) => {
    const o = ctx.createOscillator(); const g = ctx.createGain();
    o.frequency.setValueAtTime(180, t); o.frequency.exponentialRampToValueAtTime(45, t + 0.1); env(g, t, v, 0.4);
    o.connect(g).connect(comp); o.start(t); o.stop(t + 0.45);
  };
  const acide = (n, t, d, accent, ouverture) => {
    const o = ctx.createOscillator(); const f = ctx.createBiquadFilter(); const g = ctx.createGain();
    o.type = 'sawtooth'; o.frequency.value = hz(n);
    f.type = 'lowpass'; f.Q.value = 16;
    const base = 250 + 1800 * ouverture;
    f.frequency.setValueAtTime(base + (accent ? 3000 : 1200), t);
    f.frequency.exponentialRampToValueAtTime(base, t + d);
    const v = accent ? 0.3 : 0.18;
    g.gain.setValueAtTime(v, t); g.gain.setValueAtTime(v, t + d * 0.8); g.gain.exponentialRampToValueAtTime(0.001, t + d);
    o.connect(f).connect(g).connect(comp); o.start(t); o.stop(t + d + 0.02);
  };
  const charleston = (t, s) => {
    souffle(t, 0.025, s % 2 ? 0.1 : 0.18, 'highpass', 10000);
    if (s % 4 === 2) souffle(t, 0.12, 0.3, 'highpass', 6000);
  };
  const clap = (t, v) => { souffle(t, 0.18, v, 'bandpass', 1500); souffle(t + 0.012, 0.12, v * 0.6, 'bandpass', 2200); };

  const ACIDE = [33, 33, 45, 33, 36, 33, 43, 33, 33, 45, 33, 40, 33, 43, 45, 36];
  const ACCENTS = [1, 0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 1, 0];
  const TRANSPO = [0, -4, 3, -2];  // la m, fa, do, sol
  const ACCORDS = [[57, 60, 64], [53, 57, 60], [55, 60, 64], [55, 59, 62]];
  const pas = FIESTA.mesure / 16;
  const t0 = ctx.currentTime + 0.05;

  // Intro : sirène qui monte + grosses caisses qui accélèrent.
  const sir = ctx.createOscillator(); const gs = ctx.createGain();
  sir.type = 'sawtooth'; sir.frequency.setValueAtTime(220, t0); sir.frequency.exponentialRampToValueAtTime(1760, t0 + FIESTA.intro);
  gs.gain.setValueAtTime(0.05, t0); gs.gain.linearRampToValueAtTime(0.25, t0 + FIESTA.intro - 0.1); gs.gain.linearRampToValueAtTime(0, t0 + FIESTA.intro);
  sir.connect(gs).connect(comp); sir.start(t0); sir.stop(t0 + FIESTA.intro + 0.05);
  for (let i = 0, t = t0; t < t0 + FIESTA.intro - 0.05; i++, t += 0.25 / (1 + i / 6)) kick(t, 0.8);

  // Groove acide : le filtre s'ouvre mesure après mesure.
  const a = t0 + FIESTA.intro;
  for (let m = 0; m < FIESTA.mesuresA; m++) {
    for (let s = 0; s < 16; s++) {
      const t = a + (m * 16 + s) * pas;
      if (s % 4 === 0) kick(t);
      charleston(t, s);
      if (m >= 2 && (s === 4 || s === 12)) clap(t, 0.6);
      acide(ACIDE[s] + TRANSPO[m % 4], t, pas * 0.95, ACCENTS[s], m / FIESTA.mesuresA);
    }
  }

  // Montée : roulement qui accélère, acide qui grimpe d'une octave, souffle qui s'ouvre.
  const mt = t0 + FIESTA.montee;
  const n = FIESTA.mesuresMontee * 16;
  for (let i = 0; i < n; i++) {
    const t = mt + i * pas;
    const frac = i / n;
    const div = frac < 0.25 ? 4 : frac < 0.5 ? 2 : 1;
    if (i % div === 0) souffle(t, 0.1, 0.25 + 0.5 * frac, 'bandpass', 1200 + 2500 * frac);
    if (frac >= 0.75) souffle(t + pas / 2, 0.05, 0.7, 'bandpass', 3500);
    acide(ACIDE[i % 16] + 12 * Math.floor(frac * 2), t, pas * 0.9, 1, frac);
  }
  const r = ctx.createBufferSource(); const rf = ctx.createBiquadFilter(); const rg = ctx.createGain();
  r.buffer = bruit; r.loop = true; rf.type = 'bandpass'; rf.Q.value = 3;
  rf.frequency.setValueAtTime(400, mt); rf.frequency.exponentialRampToValueAtTime(9000, t0 + FIESTA.drop);
  rg.gain.setValueAtTime(0.05, mt); rg.gain.linearRampToValueAtTime(0.6, t0 + FIESTA.drop - 0.02); rg.gain.linearRampToValueAtTime(0, t0 + FIESTA.drop);
  r.connect(rf).connect(rg).connect(comp); r.start(mt); r.stop(t0 + FIESTA.drop + 0.05);

  // Drop : tout à fond, accords en stabs, arpège au-dessus.
  const d = t0 + FIESTA.drop;
  souffle(d, 2, 0.7, 'lowpass', 5000);
  for (let m = 0; m < FIESTA.mesuresDrop; m++) {
    const tr = TRANSPO[m % 4];
    const accord = ACCORDS[m % 4];
    for (let s = 0; s < 16; s++) {
      const t = d + (m * 16 + s) * pas;
      if (s % 4 === 0) kick(t, 1.1);
      charleston(t, s);
      if (s === 4 || s === 12) clap(t, 0.85);
      acide(ACIDE[s] + tr, t, pas * 0.95, ACCENTS[s], 0.6 + 0.4 * Math.sin(m / FIESTA.mesuresDrop * Math.PI));
      if ([0, 3, 6, 10, 12].includes(s)) accord.forEach(x => tonalite(x + 12, t, pas * 1.5, 'sawtooth', 0.07, 5000));
      if (m >= 4) tonalite(accord[s % 3] + 24, t, pas * 0.8, 'square', 0.05, 4000);
    }
    if (m % 4 === 0) souffle(d + m * 16 * pas, 1.5, 0.5, 'highpass', 5000);
  }

  // Coup final.
  const fin = t0 + FIESTA.fin;
  kick(fin, 1.2);
  souffle(fin, 2, 0.7, 'lowpass', 4000);
  ACCORDS[0].forEach(x => tonalite(x + 12, fin, 2.2, 'sawtooth', 0.12, 3000));
  tonalite(33, fin, 2.2, 'sawtooth', 0.3, 600);
}

function creerMoteur() {
  let ctx = null;
  const moteur = { muet: false, actif: false, clips: {}, audio: null };

  // Clips d'annonceur générés par voix.py (voix/index.json) : clé → présent.
  moteur.chargerClips = index => { moteur.clips = index || {}; };

  moteur.activer = () => {
    const Ctx = window.AudioContext || window.webkitAudioContext;
    ctx = new Ctx();
    ctx.resume();
    moteur.actif = true;
    try { speechSynthesis.speak(new SpeechSynthesisUtterance('')); } catch (e) { /* pas de voix : bandeaux seuls */ }
  };

  // Joue le son du type ; se résout à la fin prévue, avec ou sans son (les bandeaux gardent leur rythme).
  moteur.jouer = type => {
    const partition = PARTITIONS[type];
    if (!partition) return Promise.resolve();
    if (ctx && moteur.actif && !moteur.muet) {
      const sortie = ctx.createGain();
      sortie.gain.value = 0.6;
      sortie.connect(ctx.destination);
      const t0 = ctx.currentTime + 0.05;
      for (const [note, debut, d, onde, volume] of partition) {
        const osc = ctx.createOscillator();
        const env = ctx.createGain();
        osc.type = onde;
        osc.frequency.value = 440 * Math.pow(2, (note - 69) / 12);
        env.gain.setValueAtTime(0, t0 + debut);
        env.gain.linearRampToValueAtTime(volume, t0 + debut + 0.01);
        env.gain.exponentialRampToValueAtTime(0.001, t0 + debut + d);
        osc.connect(env).connect(sortie);
        osc.start(t0 + debut);
        osc.stop(t0 + debut + d + 0.05);
      }
    }
    return attendre(duree(partition) * 1000);
  };

  // Dit le texte en français ; secours : la file avance même si `onend` ne vient jamais (aucune voix installée).
  // Clip d'annonceur s'il existe, sinon voix du navigateur avec le texte complet.
  moteur.dire = (texte, clip) => new Promise(fin => {
    const limite = Math.max(4000, 90 * texte.length);
    const actif = moteur.actif && !moteur.muet;
    const avecClip = actif && !!clip && Object.prototype.hasOwnProperty.call(moteur.clips, clip) && typeof Audio !== 'undefined';
    let parle = false;
    let fait = false;
    const finir = bloquee => {
      if (fait) return;
      fait = true;
      if (bloquee && parle) speechSynthesis.cancel();  // sinon la phrase bloquée retarde toutes les suivantes
      if (bloquee && moteur.audio) moteur.audio.pause();
      moteur.audio = null;
      fin();
    };
    setTimeout(() => finir(true), limite);
    const parler = () => {
      if (fait || !actif || typeof speechSynthesis === 'undefined') return;
      parle = true;
      const u = new SpeechSynthesisUtterance(texte);
      u.lang = 'fr-FR';
      const voix = speechSynthesis.getVoices();
      u.voice = voix.find(v => /thomas/i.test(v.name) && v.lang.startsWith('fr')) || voix.find(v => v.lang.startsWith('fr')) || null;
      u.onend = () => finir(false);
      u.onerror = () => finir(false);
      speechSynthesis.speak(u);
    };
    if (avecClip) {
      const a = new Audio(`/voix/${clip}.mp3`);
      moteur.audio = a;
      let repli = false;
      const secours = () => { if (!repli) { repli = true; moteur.audio = null; parler(); } };  // clip illisible : voix du navigateur
      a.onended = () => finir(false);
      a.onerror = secours;
      a.play().catch(secours);
      return;
    }
    parler();
  });

  // Cerveau à 100 % : morceau techno original synthétisé, à fond (voir FIESTA pour le déroulé).
  // Se résout à la fin prévue, avec ou sans son (l'animation garde son rythme).
  moteur.fiesta = () => {
    if (ctx && moteur.actif && !moteur.muet) jouerTechno(ctx, moteur);
    return attendre(FIESTA.duree * 1000);
  };

  // Touche M : coupe aussi la phrase en cours.
  moteur.basculerMuet = () => {
    moteur.muet = !moteur.muet;
    if (moteur.muet && typeof speechSynthesis !== 'undefined') speechSynthesis.cancel();
    if (moteur.muet && moteur.audio) moteur.audio.pause();
    if (moteur.fiestaSortie) moteur.fiestaSortie.gain.value = moteur.muet ? 0 : 1;
    return moteur.muet;
  };

  return moteur;
}

if (typeof module !== 'undefined' && module.exports) module.exports = { FIESTA, OBJECTIFS, nouveaux, planifier, creerMoteur, dureeBandeau };
