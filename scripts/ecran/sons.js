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

  // Cerveau à 100 % : morceau techno original synthétisé, 140 BPM, compressé et à fond.
  // Se résout à la fin prévue, avec ou sans son (l'animation garde son rythme).
  moteur.fiesta = (secondes = 24) => {
    if (ctx && moteur.actif && !moteur.muet) {
      const comp = ctx.createDynamicsCompressor();
      comp.threshold.value = -10;
      comp.ratio.value = 6;
      const sortie = ctx.createGain();
      sortie.gain.value = 1;
      comp.connect(sortie).connect(ctx.destination);
      moteur.fiestaSortie = sortie;
      const bruit = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
      const canal = bruit.getChannelData(0);
      for (let i = 0; i < canal.length; i++) canal[i] = Math.random() * 2 - 1;
      const hz = n => 440 * Math.pow(2, (n - 69) / 12);
      const env = (g, t, v, d) => { g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(0.001, t + d); };
      const tonalite = (n, t, d, onde, v, filtre) => {
        const o = ctx.createOscillator(); const g = ctx.createGain();
        o.type = onde; o.frequency.value = hz(n); env(g, t, v, d);
        let x = o.connect(g);
        if (filtre) { const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.setValueAtTime(filtre, t); f.Q.value = 8; x = x.connect(f); }
        x.connect(comp); o.start(t); o.stop(t + d + 0.02);
      };
      const souffle = (t, d, v, type, freq) => {
        const s = ctx.createBufferSource(); const f = ctx.createBiquadFilter(); const g = ctx.createGain();
        s.buffer = bruit; f.type = type; f.frequency.value = freq; env(g, t, v, d);
        s.connect(f).connect(g).connect(comp); s.start(t); s.stop(t + d + 0.02);
      };
      const kick = t => {
        const o = ctx.createOscillator(); const g = ctx.createGain();
        o.frequency.setValueAtTime(160, t); o.frequency.exponentialRampToValueAtTime(40, t + 0.12); env(g, t, 1, 0.35);
        o.connect(g).connect(comp); o.start(t); o.stop(t + 0.4);
      };
      const t0 = ctx.currentTime + 0.05;
      // Montée de 2 s : sirène + souffle qui s'ouvre.
      const sir = ctx.createOscillator(); const gs = ctx.createGain();
      sir.type = 'sawtooth'; sir.frequency.setValueAtTime(220, t0); sir.frequency.exponentialRampToValueAtTime(1760, t0 + 2);
      gs.gain.setValueAtTime(0.05, t0); gs.gain.linearRampToValueAtTime(0.25, t0 + 1.9); gs.gain.linearRampToValueAtTime(0, t0 + 2);
      sir.connect(gs).connect(comp); sir.start(t0); sir.stop(t0 + 2.05);
      for (let i = 0; i < 16; i++) kick(t0 + i * 0.125 * (1 - i / 40));
      const pas = 60 / 140 / 4;
      const debut = t0 + 2;
      const accords = [[45, 57, 60, 64], [41, 53, 57, 60], [48, 55, 60, 64], [43, 55, 59, 62]];  // la m, fa, do, sol
      const mesures = Math.max(1, Math.floor((secondes - 2) / (pas * 16)));
      for (let m = 0; m < mesures; m++) {
        const [basse, ...accord] = accords[m % 4];
        for (let s = 0; s < 16; s++) {
          const t = debut + (m * 16 + s) * pas;
          if (s % 4 === 0) kick(t);
          if (s % 4 === 2) { souffle(t, 0.06, 0.35, 'highpass', 7000); tonalite(basse, t, pas * 1.8, 'sawtooth', 0.35, 900); }
          if (s % 2 === 1) souffle(t, 0.03, 0.15, 'highpass', 9000);
          if (s === 4 || s === 12) souffle(t, 0.18, 0.7, 'bandpass', 1500);
          if (m >= 2) tonalite(accord[(s * 3 + m) % 3] + 12, t, pas * 0.9, 'square', 0.12, 2500 + 2000 * Math.sin(s / 2));
          if (m >= 4 && s % 8 === 0) accord.forEach(n => tonalite(n + 12, t, pas * 7, 'sawtooth', 0.06));
        }
      }
      // Coup final.
      const fin = debut + mesures * 16 * pas;
      kick(fin); souffle(fin, 1.5, 0.6, 'lowpass', 3000);
      accords[0].forEach(n => tonalite(n + 12, fin, 2, 'sawtooth', 0.12));
    }
    return attendre((secondes + 1) * 1000);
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

if (typeof module !== 'undefined' && module.exports) module.exports = { OBJECTIFS, nouveaux, planifier, creerMoteur, dureeBandeau };
