const paths={
  bookmark:'M6 4a1.5 1.5 0 0 1 1.5-1.5h9A1.5 1.5 0 0 1 18 4v17l-6-4-6 4Z',
  day:'M16 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0M12 2v2M12 20v2M2 12h2m16 0h2M5 5l1.6 1.6m10.8 10.8L19 19M5 19l1.6-1.6M17.4 6.6 19 5',
  gold:'M3 16h18M5 20h14M7 16a5 5 0 0 1 10 0M12 8V4M3 8l2 2m14 0 2-2',
  blue:'M21 13A9 9 0 1 1 11 3a7 7 0 0 0 10 10M17 3v5m-2.5-2.5h5',
  rain:'M7 14a4.5 4.5 0 0 1-.4-9A6 6 0 0 1 17 8a3.25 3.25 0 1 1 1 6H7M8 17l-1 2m6-2-2 4m7-4-1 2',
  map:'M3 5l6-2 6 3 6-2v15l-6 2-6-3-6 2ZM9 3v15m6-12v15',
  path:'M7 6a2 2 0 1 1-4 0 2 2 0 1 1 4 0M21 18a2 2 0 1 1-4 0 2 2 0 1 1 4 0M7 6h10a3 3 0 1 1 0 6H7a3 3 0 0 0 0 6h10',
  expand:'M3 9V3h6M15 3h6v6M3 15v6h6m6 0h6v-6',
  shrink:'M9 3v6H3m18 0h-6V3M3 15h6v6m6 0v-6h6',
  info:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M11 11h1v5m-1.4 0h2.8m-1.4-9v.6',
  help:'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M8.8 9a3.15 3.15 0 1 1 4.8 2.6q-1.6.8-1.6 2.6m0 2.8v.25',
  list:'M3 3h7v7H3ZM14 3h7v7h-7ZM3 14h7v7H3Zm11 0h7v7h-7Z',
  prev:'M3 12h18M10 5l-7 7 7 7',
  next:'M3 12h18M14 5l7 7-7 7',
  plus:'M4 12h16M12 4v16', minus:'M4 12h16',
  reset:'M3 4v6h6M3.5 10a8.8 8.8 0 1 1 .8 6',
  spin:'M8 17C-5 14 4 4 17 8c7 2 6 7-1 9m-5-2 3 2-3 2M12 3v6',
  pause:'M8 5v14M16 5v14',
  pin:'M19.4 10c0 5.4-7.4 11.5-7.4 11.5S4.6 15.4 4.6 10a7.4 7.4 0 1 1 14.8 0ZM14.5 10a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0',
  hide:'M3 3l18 18M9 5.5C14 4 19 7 22 12l-3.5 4.2M6 7.5 2 12c3 5 8 8 14 6M9 10q-2 6 5 5',
  show:'M2 12q10-14 20 0Q12 26 2 12ZM15 12a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
  close:'M5 5l14 14M5 19 19 5',
  arrow:'M5 15l7-7 7 7',
  go:'M9 5l7 7-7 7',
  here:'M4 13l5 5L20 6'
};
export function icon(key){
  const svg=document.createElementNS('http://www.w3.org/2000/svg','svg');
  svg.setAttribute('viewBox','0 0 24 24');
  svg.setAttribute('class','icon');
  svg.setAttribute('aria-hidden','true');
  const path=document.createElementNS(svg.namespaceURI,'path');
  path.setAttribute('d',paths[key]);
  svg.append(path);
  return svg;
}
export function setIcon(button,key){
  button.querySelector('svg')?.remove();button.prepend(icon(key));
}
