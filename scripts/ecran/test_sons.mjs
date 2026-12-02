// Tests de la file des annonces : node --test scripts/ecran/test_sons.mjs
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { nouveaux, planifier } = require('./sons.js');

const RANGS = { jalon: 7, palier: 6, cerveau: 5, tache: 4, fusion: 3, push: 2, case: 1 };
const ev = (id, type, texte = `${type} ${id}`) => ({ id, type, rang: RANGS[type], texte, cles: [] });

test('premier chargement : pas de rejeu', () => {
  const r = nouveaux(null, { session: 's1', evenements: [ev(3, 'case'), ev(5, 'push')] });
  assert.deepEqual(r.lot, []);
  assert.deepEqual(r.suivi, { session: 's1', vu: 5 });
});

test('nouveaux événements seulement', () => {
  const r = nouveaux({ session: 's1', vu: 5 }, { session: 's1', evenements: [4, 5, 6, 7].map(i => ev(i, 'case')) });
  assert.deepEqual(r.lot.map(e => e.id), [6, 7]);
  assert.equal(r.suivi.vu, 7);
});

test('nouvelle session : pas de rejeu', () => {
  const r = nouveaux({ session: 's1', vu: 87 }, { session: 's2', evenements: [ev(1, 'case'), ev(2, 'push')] });
  assert.deepEqual(r.lot, []);
  assert.deepEqual(r.suivi, { session: 's2', vu: 2 });
});

test('planifier : le plus haut rang gagne', () => {
  const p = planifier([ev(1, 'case', 'a'), ev(2, 'jalon', 'j'), ev(3, 'fusion', 'f')]);
  assert.equal(p.son, 'jalon');
  assert.equal(p.objectif.type, 'jalon');
  assert.deepEqual(p.voix, ['j', 'f', 'a']);
});

test('planifier : rafale', () => {
  const p = planifier([1, 2, 3, 4, 5, 6, 7].map(i => ev(i, 'case')));
  assert.equal(p.voix.length, 5);
  assert.equal(p.voix[4], '… et 3 autres');
});

test("planifier : pas d'objectif", () => {
  const p = planifier([ev(1, 'push')]);
  assert.equal(p.objectif, null);
  assert.equal(p.son, 'push');
});

test('planifier : lot vide', () => {
  assert.deepEqual(planifier([]), { son: null, objectif: null, voix: [] });
});
