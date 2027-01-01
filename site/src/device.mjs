import {readFileSync} from 'node:fs';
export const device=JSON.parse(readFileSync('public/assets/files/hw05-device.json','utf8'));
export const p=device.getprop;
