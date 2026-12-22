import assert from 'node:assert/strict';
import fs from 'node:fs';
import {normalizeHex,contrast,labelSvg,readSavedColors,palettes,singleColors,hslToHex,hexToHsl,adjustTone,sourceInkColors,cleanInkColors,readSavedInkColors,randomPalette,accents} from '../dist/color.js';
assert.equal(normalizeHex('abc'),'#AABBCC');assert.equal(normalizeHex('#a1b2c3'),'#A1B2C3');assert.equal(normalizeHex('red'),null);assert.equal(normalizeHex('#fff<script>'),null);
assert.equal(contrast('#000000','#FFFFFF'),21);assert.equal(contrast('#123456','#123456'),1);
const source=JSON.parse(fs.readFileSync(new URL('../dist/assets/source.json',import.meta.url)));
for(const f of source.flavors){const template=fs.readFileSync(new URL(`../dist/assets/${f.id}.template.svg`,import.meta.url),'utf8');const original=fs.readFileSync(new URL(`../dist/assets/${f.id}.svg`,import.meta.url),'utf8');assert.equal(labelSvg(template,f.original),original);const changed=labelSvg(template,'#123456');assert.equal(changed.replace('#123456',f.original),original);assert.equal(template.split('__BACKGROUND__').length,2);assert.equal(f.widthMM,204);assert.equal(f.heightMM,88);assert.ok(labelSvg(template,'#123456',true).includes('width="204mm" height="88mm"'));}
assert.deepEqual(readSavedColors(source.flavors,'["broken"]',''),source.flavors.map(f=>f.original));assert.deepEqual(readSavedColors(source.flavors,'bad',''),source.flavors.map(f=>f.original));assert.deepEqual(readSavedColors(source.flavors,'null','#colors=591641-203C95-00604B-E53582'),palettes[1].colors);
assert.equal(palettes.length,124);assert.equal(new Set(palettes.map(p=>JSON.stringify(p.colors))).size,124);assert.equal(singleColors.length,216);assert.equal(new Set(singleColors.map(c=>c.hex)).size,216);
assert.equal(hslToHex(0,100,50),'#FF0000');assert.equal(hslToHex(120,100,50),'#00FF00');assert.equal(hslToHex(240,100,50),'#0000FF');assert.equal(hslToHex(360,100,50),'#FF0000');assert.equal(hslToHex(180,200,-20),'#000000');
for(const p of palettes)for(const c of p.colors){assert.equal(normalizeHex(c),c);assert.equal(hslToHex(...hexToHsl(c)),c);assert.equal(adjustTone(c,0,0,0),c);}
for(const c of singleColors)assert.equal(hslToHex(...hexToHsl(c.hex)),c.hex);
const templates=source.flavors.map(f=>fs.readFileSync(new URL(`../dist/assets/${f.id}.template.svg`,import.meta.url),'utf8'));
for(const[i,template]of templates.entries()){
 const inks=sourceInkColors(template);assert.ok(inks.length>=18);assert.ok(accents[source.flavors[i].id].every(c=>inks.includes(c)));
 const edited=labelSvg(template,'#123456',false,{[inks[0]]:'#A1B2C3'});const baseline=labelSvg(template,source.flavors[i].original);
 assert.equal(edited.replace(/#[0-9a-f]{6}\b/gi,'#COLOR'),baseline.replace(/#[0-9a-f]{6}\b/gi,'#COLOR'));assert.ok(edited.includes('#A1B2C3'));assert.ok(!edited.toUpperCase().includes(inks[0]));
 assert.deepEqual(cleanInkColors(template,{[inks[0]]:'nope','#BADBAD':'#FFFFFF'}),{});
}
const edits=templates.map(t=>({[sourceInkColors(t)[0]]:'#123456'}));const hash='#'+new URLSearchParams({colors:'841525-182D55-104424-D85195',inks:JSON.stringify(edits)});
assert.deepEqual(readSavedInkColors(templates,null,hash),edits);assert.deepEqual(readSavedInkColors(templates,JSON.stringify(edits),'#colors=841525-182D55-104424-D85195'),[{},{},{},{}]);assert.deepEqual(readSavedInkColors(templates,'invalid',''),[{},{},{},{}]);
for(const family of ['all','deep','vivid','pastel','earth','neon','mono']){const result=randomPalette(family,()=>.42);assert.equal(result.length,4);assert.ok(result.every(c=>normalizeHex(c)===c));}
console.log('PASS: HEX validation, contrast calculations, malformed state fallback, shared palette, all 4 unchanged vector artworks, background-only replacement and physical SVG dimensions.');
console.log('PASS: 124 unique palettes, 216 unique colors, HSL conversions, exact color round trips, ink edits preserve all vector geometry, malformed ink rejection and share-link ink restoration.');
