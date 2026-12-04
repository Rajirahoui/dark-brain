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

// Fiesta du 100 % : déroulé en secondes depuis le lancement. Intro (sirène), groove, montée (sortie du corps),
// un temps de silence total (« le vide »), puis le drop.
const FIESTA = { bpm: 155, intro: 2, mesuresA: 8, mesuresMontee: 4, mesuresDrop: 16 };
FIESTA.temps = 60 / FIESTA.bpm;
FIESTA.mesure = FIESTA.temps * 4;
FIESTA.montee = FIESTA.intro + FIESTA.mesuresA * FIESTA.mesure;
FIESTA.drop = FIESTA.montee + FIESTA.mesuresMontee * FIESTA.mesure;
FIESTA.vide = FIESTA.drop - FIESTA.temps;
FIESTA.fin = FIESTA.drop + FIESTA.mesuresDrop * FIESTA.mesure;
FIESTA.duree = FIESTA.fin + 3;
FIESTA.mots = ['100 %', 'HARD', 'TECHNO', '🧠', 'BOUM', '100 %', 'HORS DU CORPS', '🔥'];

// Chanson de la fiesta : fichier local scripts/ecran/musique/fiesta.mp3 (jamais commité : musique sous droits).
// Temps en secondes dans le fichier : on démarre à `debut`, le gros refrain tombe à `refrain`, on joue encore
// `apres` secondes puis on baisse le son en `fondu` secondes. Réglables dans musique/fiesta.json.
const CHANSON_DEFAUT = { debut: 49.86, refrain: 59.86, bpm: 128.5, apres: 32, fondu: 3 };

// Même déroulé que FIESTA, mais calé sur la chanson : la montée finit pile au refrain.
function chronologieChanson(cfg) {
  const c = { ...CHANSON_DEFAUT, ...(cfg || {}) };
  const temps = 60 / c.bpm;
  const drop = c.refrain - c.debut;
  const fin = drop + c.apres;
  return { chanson: true, debut: c.debut, fondu: c.fondu, temps, montee: Math.min(2, drop / 2), drop, vide: drop - temps,
    fin, duree: fin + c.fondu, mots: ['100 %', 'FREED', 'FROM', 'DESIRE', '🧠', '100 %', 'HORS DU CORPS', '🔥'] };
}

// Hard techno originale, tout synthétisé : grosse caisse saturée avec son rumble (réverbe filtrée et distordue,
// étouffée à chaque coup), basse acide saturée, stabs industriels, charleston en double croches, sirènes.
function jouerTechno(ctx, moteur) {
  const comp = ctx.createDynamicsCompressor();
  comp.threshold.value = -8;
  comp.ratio.value = 12;
  comp.attack.value = 0.001;
  comp.release.value = 0.08;
  const sortie = ctx.createGain();
  sortie.gain.value = 1;
  comp.connect(sortie).connect(ctx.destination);
  moteur.fiestaSortie = sortie;

  const bruit = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate);
  const canal = bruit.getChannelData(0);
  for (let i = 0; i < canal.length; i++) canal[i] = Math.random() * 2 - 1;
  const courbe = k => {
    const c = new Float32Array(2048);
    for (let i = 0; i < c.length; i++) { const x = i * 2 / c.length - 1; c[i] = (1 + k) * x / (1 + k * Math.abs(x)); }
    return c;
  };
  const saturation = (k, v) => {
    const s = ctx.createWaveShaper(); const g = ctx.createGain();
    s.curve = courbe(k); s.oversample = '2x'; g.gain.value = v;
    s.connect(g).connect(comp);
    return s;
  };
  const sat = saturation(25, 0.45);       // kick, acide, stabs
  const satDure = saturation(80, 0.35);   // sirènes et cris

  // Rumble : la grosse caisse part dans une réverbe, filtrée en bas puis tordue.
  const ir = ctx.createBuffer(2, ctx.sampleRate * 1.2, ctx.sampleRate);
  for (let c = 0; c < 2; c++) {
    const d = ir.getChannelData(c);
    for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / d.length, 3);
  }
  const rumbleIn = ctx.createGain();
  const rev = ctx.createConvolver(); rev.buffer = ir;
  const bas = ctx.createBiquadFilter(); bas.type = 'lowpass'; bas.frequency.value = 170; bas.Q.value = 2;
  const haut = ctx.createBiquadFilter(); haut.type = 'highpass'; haut.frequency.value = 35;
  const rumbleSat = ctx.createWaveShaper(); rumbleSat.curve = courbe(60);
  const rumble = ctx.createGain(); rumble.gain.value = 0.9;
  rumbleIn.connect(rev).connect(bas).connect(haut).connect(rumbleSat).connect(rumble).connect(comp);

  const hz = n => 440 * Math.pow(2, (n - 69) / 12);
  const env = (g, t, v, d) => { g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.001, t + d); };
  const souffle = (t, d, v, type, freq) => {
    const s = ctx.createBufferSource(); const f = ctx.createBiquadFilter(); const g = ctx.createGain();
    s.buffer = bruit; f.type = type; f.frequency.value = freq; env(g, t, v, d);
    s.connect(f).connect(g).connect(comp); s.start(t); s.stop(t + d + 0.02);
  };
  const kick = (t, v = 1, avecRumble = true) => {
    const o = ctx.createOscillator(); const g = ctx.createGain();
    o.frequency.setValueAtTime(240, t); o.frequency.exponentialRampToValueAtTime(48, t + 0.07); env(g, t, v, 0.32);
    o.connect(g).connect(sat);
    if (avecRumble) {
      g.connect(rumbleIn);
      rumble.gain.setValueAtTime(0.05, t);  // le rumble s'efface sous le coup puis revient
      rumble.gain.linearRampToValueAtTime(0.9, t + FIESTA.temps * 0.6);
    }
    o.start(t); o.stop(t + 0.36);
    souffle(t, 0.012, 0.5, 'highpass', 3000);  // clic d'attaque
  };
  const acide = (n, t, d, accent, ouverture) => {
    const o = ctx.createOscillator(); const f = ctx.createBiquadFilter(); const g = ctx.createGain();
    o.type = 'sawtooth'; o.frequency.value = hz(n);
    f.type = 'lowpass'; f.Q.value = 20;
    const base = 300 + 2500 * ouverture;
    f.frequency.setValueAtTime(base + (accent ? 4000 : 1500), t);
    f.frequency.exponentialRampToValueAtTime(base, t + d);
    const v = accent ? 0.35 : 0.22;
    g.gain.setValueAtTime(v, t); g.gain.setValueAtTime(v, t + d * 0.8); g.gain.exponentialRampToValueAtTime(0.001, t + d);
    o.connect(f).connect(g).connect(sat); o.start(t); o.stop(t + d + 0.02);
  };
  const stab = (t, notes, v = 0.12) => notes.forEach(n => {  // accord dissonant, métallique
    const o = ctx.createOscillator(); const f = ctx.createBiquadFilter(); const g = ctx.createGain();
    o.type = 'square'; o.frequency.value = hz(n);
    f.type = 'bandpass'; f.frequency.value = 1400; f.Q.value = 3; env(g, t, v, 0.14);
    o.connect(f).connect(g).connect(sat); o.start(t); o.stop(t + 0.16);
  });
  const sirene = (t, d, de, a, v) => {
    const o = ctx.createOscillator(); const g = ctx.createGain();
    o.type = 'sawtooth'; o.frequency.setValueAtTime(de, t); o.frequency.exponentialRampToValueAtTime(a, t + d);
    g.gain.setValueAtTime(v, t); g.gain.linearRampToValueAtTime(0, t + d);
    o.connect(g).connect(satDure); o.start(t); o.stop(t + d + 0.02);
  };
  const charleston = (t, s, fort = 1) => {
    souffle(t, 0.02, (s % 2 ? 0.12 : 0.2) * fort, 'highpass', 10000);
    if (s % 4 === 2) souffle(t, 0.1, 0.35 * fort, 'highpass', 6500);
  };
  const clap = (t, v) => { souffle(t, 0.16, v, 'bandpass', 1600); souffle(t + 0.01, 0.1, v * 0.7, 'bandpass', 2400); };

  const ACIDE = [33, 33, 45, 33, 34, 33, 46, 33, 33, 45, 34, 33, 40, 33, 46, 45];  // la phrygien : sombre
  const ACCENTS = [1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 0, 1, 1, 0];
  const TRANSPO = [0, 0, 3, 1];
  const STAB = [69, 70, 76];  // la, si bémol, mi : ça grince
  const pas = FIESTA.mesure / 16;
  const t0 = ctx.currentTime + 0.05;

  // Intro : sirène + grosses caisses qui accélèrent.
  sirene(t0, FIESTA.intro, 110, 1760, 0.5);
  for (let i = 0, t = t0; t < t0 + FIESTA.intro - 0.05; i++, t += 0.22 / (1 + i / 5)) kick(t, 0.8, false);

  // Groove : rumble dès la première mesure, l'acide arrive et s'ouvre.
  const a = t0 + FIESTA.intro;
  for (let m = 0; m < FIESTA.mesuresA; m++) {
    for (let s = 0; s < 16; s++) {
      const t = a + (m * 16 + s) * pas;
      if (s % 4 === 0) kick(t);
      charleston(t, s);
      if (m >= 2 && (s === 4 || s === 12)) clap(t, 0.6);
      if (m >= 2 && s === 14) stab(t, STAB);
      if (m >= 3) acide(ACIDE[s] + TRANSPO[m % 4], t, pas * 0.95, ACCENTS[s], (m - 3) / (FIESTA.mesuresA - 3));
    }
  }

  // Montée : on décolle. Plus de grosse caisse, roulement, acide qui grimpe, puis la grosse caisse revient
  // de plus en plus serrée, et le dernier temps est vide.
  const mt = t0 + FIESTA.montee;
  const n = FIESTA.mesuresMontee * 16;
  const coupe = n - 4;
  for (let i = 0; i < coupe; i++) {
    const t = mt + i * pas;
    const frac = i / n;
    const mesure = Math.floor(i / 16);
    const div = mesure === 0 ? 4 : mesure === 1 ? 2 : 1;
    if (i % div === 0) souffle(t, 0.09, 0.2 + 0.6 * frac, 'bandpass', 1000 + 4000 * frac);
    if (mesure === 3) souffle(t + pas / 2, 0.04, 0.7, 'bandpass', 4500);
    if (mesure === 2 && i % 4 === 0) kick(t, 0.9, false);
    if (mesure === 3 && i % (i < 56 ? 2 : 1) === 0) kick(t, 0.9, false);
    acide(ACIDE[i % 16] + 12 * Math.min(2, mesure), t, pas * 0.9, 1, frac);
    if (i % 16 === 0) stab(t, STAB.map(x => x + 12 * mesure), 0.1);
  }
  const r = ctx.createBufferSource(); const rf = ctx.createBiquadFilter(); const rg = ctx.createGain();
  const vide = t0 + FIESTA.vide;
  r.buffer = bruit; r.loop = true; rf.type = 'bandpass'; rf.Q.value = 4;
  rf.frequency.setValueAtTime(300, mt); rf.frequency.exponentialRampToValueAtTime(11000, vide);
  rg.gain.setValueAtTime(0.05, mt); rg.gain.linearRampToValueAtTime(0.7, vide - 0.01); rg.gain.linearRampToValueAtTime(0, vide);
  r.connect(rf).connect(rg).connect(comp); r.start(mt); r.stop(vide + 0.02);
  sirene(mt, FIESTA.vide - FIESTA.montee, 80, 3000, 0.3);

  // Drop : tout tape. Toutes les 4 mesures : crash, sirène qui plonge, rafale de charleston.
  const d = t0 + FIESTA.drop;
  for (let m = 0; m < FIESTA.mesuresDrop; m++) {
    const tr = TRANSPO[m % 4];
    const fort = m >= 8 ? 1.4 : 1;
    if (m % 4 === 0) { souffle(d + m * 16 * pas, 1.8, 0.75, 'highpass', 4000); sirene(d + m * 16 * pas, FIESTA.temps * 2, 2400, 90, 0.35); }
    for (let s = 0; s < 16; s++) {
      const t = d + (m * 16 + s) * pas;
      if (s % 4 === 0) kick(t, 1.15);
      charleston(t, s, fort);
      if (s === 4 || s === 12) clap(t, 0.85);
      acide(ACIDE[s] + tr + (m >= 8 && s % 2 ? 12 : 0), t, pas * 0.95, ACCENTS[s], 0.55 + 0.45 * Math.abs(Math.sin(m * Math.PI / 4)));
      if ([3, 6, 11, 14].includes(s)) stab(t, STAB.map(x => x + tr));
      if (m % 4 === 3 && s >= 12) souffle(t + pas / 2, 0.02, 0.3, 'highpass', 9000);
    }
  }

  // Coup final : grosse caisse, crash, sirène qui tombe, le rumble traîne.
  const fin = t0 + FIESTA.fin;
  kick(fin, 1.3);
  souffle(fin, 2.5, 0.8, 'lowpass', 5000);
  sirene(fin, 2.5, 1200, 40, 0.4);
  stab(fin, STAB, 0.2);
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
  // Chanson locale : préchargée ; absente ou illisible → techno synthétisée.
  moteur.chanson = null;
  // Le fichier est chargé en mémoire : le serveur ne sert pas de morceaux (Range), sans quoi on ne pourrait pas
  // sauter au début du passage choisi.
  moteur.chargerChanson = (cfg, src = '/musique/fiesta.mp3') => {
    if (typeof Audio === 'undefined' || typeof fetch === 'undefined') return Promise.resolve();
    return fetch(src).then(r => (r.ok ? r.blob() : Promise.reject(new Error(String(r.status))))).then(blob => {
      const a = new Audio(URL.createObjectURL(blob));
      a.preload = 'auto';
      a.addEventListener('canplaythrough', () => { moteur.chanson = { audio: a, T: chronologieChanson(cfg) }; }, { once: true });
      a.addEventListener('error', () => { moteur.chanson = null; });
      a.load();
    }).catch(() => { moteur.chanson = null; });  // pas de chanson : techno synthétisée
  };

  // Déroulé de la prochaine fiesta : la chanson si elle est prête et que le son est actif, sinon FIESTA.
  moteur.chronologie = () => (moteur.chanson && moteur.actif && !moteur.muet ? moteur.chanson.T : FIESTA);

  // Joue la fiesta selon T et appelle `auDemarrage(ecoule)` quand le son part (tout de suite sans son), avec les
  // secondes déjà jouées : l'animation se cale sur la position réelle de la musique. Se résout à la fin de T.
  moteur.fiesta = (T = FIESTA, auDemarrage = () => {}) => new Promise(fin => {
    let parti = false;
    const partir = () => {
      if (parti) return;
      parti = true;
      const ecoule = T.chanson && moteur.chanson ? Math.max(0, moteur.chanson.audio.currentTime - T.debut) : 0;
      auDemarrage(ecoule);
      setTimeout(fin, (T.duree - ecoule) * 1000);
    };
    if (T.chanson && moteur.chanson) {
      const a = moteur.chanson.audio;
      moteur.fiestaAudio = a;
      a.volume = moteur.muet ? 0 : 1;
      a.currentTime = T.debut;
      a.addEventListener('playing', partir, { once: true });
      // Fondu à partir de T.fin, puis arrêt.
      const pas = 50;
      const fondu = () => {
        const debutFondu = Date.now();
        const id = setInterval(() => {
          const x = Math.min(1, (Date.now() - debutFondu) / (T.fondu * 1000));
          if (!moteur.muet) a.volume = Math.max(0, 1 - x);
          if (x >= 1) { clearInterval(id); a.pause(); moteur.fiestaAudio = null; }
        }, pas);
      };
      a.addEventListener('playing', () => setTimeout(fondu, (T.fin - (a.currentTime - T.debut)) * 1000), { once: true });
      a.play().catch(partir);  // lecture refusée : l'animation part quand même, sans son
      setTimeout(partir, 3000);  // secours si 'playing' ne vient jamais
      return;
    }
    if (ctx && moteur.actif && !moteur.muet) jouerTechno(ctx, moteur);
    partir();
  });

  // Touche M : coupe aussi la phrase en cours.
  moteur.basculerMuet = () => {
    moteur.muet = !moteur.muet;
    if (moteur.muet && typeof speechSynthesis !== 'undefined') speechSynthesis.cancel();
    if (moteur.muet && moteur.audio) moteur.audio.pause();
    if (moteur.fiestaSortie) moteur.fiestaSortie.gain.value = moteur.muet ? 0 : 1;
    if (moteur.fiestaAudio) moteur.fiestaAudio.volume = moteur.muet ? 0 : 1;
    return moteur.muet;
  };

  return moteur;
}

if (typeof module !== 'undefined' && module.exports) module.exports = { FIESTA, CHANSON_DEFAUT, chronologieChanson, OBJECTIFS, nouveaux, planifier, creerMoteur, dureeBandeau };
