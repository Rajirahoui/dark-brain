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

  // Touche M : coupe aussi la phrase en cours.
  moteur.basculerMuet = () => {
    moteur.muet = !moteur.muet;
    if (moteur.muet && typeof speechSynthesis !== 'undefined') speechSynthesis.cancel();
    if (moteur.muet && moteur.audio) moteur.audio.pause();
    return moteur.muet;
  };

  return moteur;
}

if (typeof module !== 'undefined' && module.exports) module.exports = { OBJECTIFS, nouveaux, planifier, creerMoteur, dureeBandeau };
