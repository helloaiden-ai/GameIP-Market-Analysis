'use strict';
const byId = id => document.getElementById(id);
const {interest, supply, pilot} = JSON.parse(byId('data').textContent);
const integer = n => n.toLocaleString('en-US');
const yen = n => n === null ? '—' : '¥' + integer(n);
const colours = {Caleb:'#354fa9', Sylus:'#b14231', Zayne:'#086d61', Xavier:'#89509e', Rafayel:'#976511'};
const dateText = day => new Date(day + 'T00:00:00Z').toLocaleDateString('en-GB',
  {day:'numeric', month:'short', year:'numeric', timeZone:'UTC'});

function table(id, headings, rows) {
  byId(id).innerHTML = '<table><thead><tr>' + headings.map(h => '<th scope="col">' + h + '</th>').join('') +
    '</tr></thead><tbody>' + rows.map(row => '<tr><th scope="row">' + row[0] + '</th>' +
    row.slice(1).map(cell => '<td>' + cell + '</td>').join('') + '</tr>').join('') + '</tbody></table>';
}

function bars(id, items, fmt) {
  const max = Math.max(...items.map(r => r.value), 1);
  byId(id).innerHTML = items.map(r => '<div class="barrow"><span>' + r.label +
    '</span><div class="track"><i style="width:' + (100*r.value/max) + '%;background:' +
    r.colour + '"></i></div><b>' + fmt(r.value) + '</b></div>').join('');
}

const period = byId('period'), weeks = byId('weeks'), cursor = byId('cursor');
Object.keys(interest.windows).forEach(label => {
  const text = label === 'Aligned quarter' ? 'Before the July snapshot' : label;
  period.add(new Option(text, label));
});
Object.keys(interest.windows[period.value]).forEach(n => weeks.add(new Option(n + ' weeks', n)));
weeks.value = '13';

function plot(run) {
  const names = run.rows.slice(0, 2).map(r => r.name);
  const start = interest.dates.indexOf(run.start);
  const series = names.map(name => interest.values.slice(start, start + Number(weeks.value))
    .map(row => row[interest.names.indexOf(name)]));
  const top = Math.ceil(Math.max(1, ...series.flat()) / 10) * 10;
  const x = i => 36 + i * 436 / (series[0].length - 1);
  const y = v => 154 - 136 * v / top;
  const i = Number(cursor.value);
  const day = dateText(interest.dates[start+i]);
  byId('legend').innerHTML = names.map((name,j) => '<span><i style="background:' +
    colours[name] + '"></i>' + name + (j ? ' · dashed' : '') + '</span>').join('');
  let svg = '<svg viewBox="0 0 488 174" role="img" aria-label="Weekly search indices for ' +
    names.join(' and ') + '. Use the slider to read each week.">';
  for (const mark of [0, top/2, top]) {
    svg += '<path d="M36 ' + y(mark) + 'h436" stroke="#d6e0e9"/><text x="29" y="' +
      (y(mark)+5) + '" text-anchor="end" fill="#465d74" font-size="14">' + mark + '</text>';
  }
  svg += '<path d="M' + x(i) + ' 12V158" stroke="#6b819b" stroke-dasharray="3 3"/>';
  series.forEach((s,j) => {
    const ink = colours[names[j]];
    svg += '<polyline points="' + s.map((v,k) => x(k) + ',' + y(v)).join(' ') + '" fill="none" stroke="' +
      ink + '" stroke-linejoin="round" stroke-width="3" ' + (j ? 'stroke-dasharray="7 4"' : '') + '/>' +
      '<circle cx="' + x(i) + '" cy="' + y(s[i]) + '" r="' + (j ? 4 : 6) + '" fill="' + ink + '"/>';
  });
  byId('linechart').innerHTML = svg + '</svg>';
  const labels = ['Week of ' + day, ...series.map((s,j) => names[j] + ' ' + s[i])];
  byId('point').innerHTML = labels.map(t => '<span>' + t + '</span>').join('');
  cursor.setAttribute('aria-valuetext', labels.join(', '));
}

function showInterest() {
  const run = interest.windows[period.value][weeks.value];
  byId('span').textContent = 'Weeks starting ' + dateText(run.start) + ' – ' + dateText(run.last);
  bars('ranking', run.rows.map(r => ({label:r.name, value:r.mean, colour:colours[r.name]})), n => n.toFixed(2));
  cursor.max = Number(weeks.value)-1;
  cursor.value = cursor.max;
  cursor.oninput = () => plot(run);
  plot(run);
  const notes = {
    'Aligned quarter':'The last full week ends 28 June 2025, before the 4 July listing reference date.',
    'With overlap week':'The week starting 29 June includes days after the 4 July reference date. Use this as a sensitivity check.',
    'Later update':'The last exported week may be partial. These readings postdate the marketplace sample.',
    'Update without last week':'This check drops the potentially partial last week. It still uses a later cutoff than the marketplace sample.'
  };
  const top = run.rows.filter(r => r.rank === 1).map(r => r.name);
  byId('windowNote').textContent = top.join(' and ') + (top.length > 1 ? ' tie for first. ' : ' leads. ') + notes[period.value];
  table('robust', ['Name','Median','Peak','Zeros','Leads after omissions'], run.rows.map(r =>
    [r.name,r.median,r.peak,r.zeros,r.leave_one_out_leads + ' / ' + weeks.value]));
}
period.onchange = weeks.onchange = showInterest;
showInterest();
table('replay', ['Rule','Hits','Periods'], Object.entries(interest.replay).map(([k,v]) => [k,v.hits,v.rounds]));

const merch = supply.merchandise, puzzles = supply.puzzles, measure = byId('measure');
function showSupply() {
  const key = measure.value;
  const rows = [...supply.formats].sort((a,b) => b[key]-a[key]);
  const count = merch.strict[key] ?? rows.reduce((sum,r) => sum + r[key], 0);
  byId('base').textContent = integer(count) + ' eligible listings' +
    (key === 'active_single_tag' ? ' · exactly one tag' : ' · formats may overlap');
  bars('formats', rows.map(r => ({label:r.format,value:r[key],colour:'#086d61'})), integer);
  table('prices', ['Format','25th','Median','75th'], rows.map(r =>
    [r.format, yen(r.p25_jpy), yen(r.median_jpy), yen(r.p75_jpy)]));
  const notes = {
    active:'Plush leads by just seven active listings. Ten sellers account for 608 of 748 plush listings with known sellers, so high counts can reflect a few large inventories.',
    total:'Badges lead when sold and trading listings are included. These statuses span different listing ages and cannot measure a sales rate.',
    created_in_window:'These listings were created from 30 March through 28 June 2025 and were still visible in the extract. Earlier removals are unknown.',
    active_created_in_window:'Badges lead among active listings created in the aligned quarter. We only know the status at collection.',
    active_single_tag:'This view excludes listings with multiple detected formats. A single keyword category can still include bundles.'
  };
  byId('supplyNote').textContent = notes[key];
}
measure.onchange = showSupply;
showSupply();
table('flow', ['Selection','Sylus search','Puzzle search'], [
  ['Source rows',integer(merch.raw),integer(puzzles.raw)],
  ['Distinct IDs',integer(merch.unique),integer(puzzles.unique)],
  ['Game + Sylus / puzzle term',integer(merch.strict.total),integer(puzzles.tagged.total)],
  ['Active among matches',integer(merch.strict.active),integer(puzzles.tagged.active)],
  ['Median active ask',yen(merch.strict.median_jpy),yen(puzzles.tagged.median_jpy)]
]);

const fields = {
  price_jpy:'Selling price (¥)', production_pack_jpy:'Production and packing (¥)',
  fulfilment_jpy:'Fulfilment per order (¥)', variable_fee_pct:'Fees and royalties (%)',
  fixed_cost_jpy:'Fixed costs (¥)', minimum_units:'Supplier minimum (units)',
  visitors_per_arm:'Visitors per version'
};
for (const [k,label] of Object.entries(fields)) {
  const el = document.createElement('label');
  el.textContent = label;
  const input = document.createElement('input');
  input.id = k;
  input.type = 'number';
  input.min = ['price_jpy', 'visitors_per_arm'].includes(k) ? 1 : 0;
  input.max = k === 'variable_fee_pct' ? 100 : 10000000;
  input.step = 1;
  input.required = true;
  el.append(input);
  byId('fields').append(el);
}
function calculate() {
  const p = {};
  const target = byId('target'), reason = byId('reason'), metrics = byId('metrics');
  metrics.replaceChildren();
  target.textContent = '—';
  for (const k of Object.keys(fields)) {
    const el = byId(k);
    if (!el.validity.valid) {
      reason.textContent = 'Enter a whole number between ' + el.min + ' and ' + integer(Number(el.max)) +
        ' for ' + fields[k].toLowerCase() + '.';
      return;
    }
    p[k] = el.valueAsNumber;
  }
  // Work in hundredths of a yen so exact break-even counts stay exact.
  const margin = p.price_jpy * (100 - p.variable_fee_pct) - 100 * (p.production_pack_jpy + p.fulfilment_jpy);
  const details = [['Contribution per order', yen(margin/100)]];
  if (margin <= 0) {
    reason.textContent = 'Pause. Each order leaves zero or negative contribution. Revisit price or costs.';
  } else {
    const breakeven = Math.ceil(100 * p.fixed_cost_jpy / margin);
    const gate = Math.max(p.minimum_units, breakeven);
    target.textContent = integer(gate);
    reason.textContent = gate > p.visitors_per_arm ? 'The target exceeds the number of visitors in this arm.' :
      gate > breakeven ? 'The supplier minimum sets the order count.' :
      gate === 0 ? 'No fixed costs or order minimum. Require paid demand before production.' :
      'This covers the assumed fixed costs and supplier minimum.';
    details.push(['Break-even orders', integer(breakeven)],
      ['Required conversion', (100*gate / p.visitors_per_arm).toLocaleString('en-US',{maximumFractionDigits:3}) + '%'],
      ['Surplus at threshold', yen((gate*margin - p.fixed_cost_jpy*100)/100)]);
  }
  metrics.innerHTML = details.map(([k,v]) => '<div class="entry"><span>' + k + '</span><b>' + v + '</b></div>').join('');
}
function resetPilot() {
  for (const [k,val] of Object.entries(pilot.inputs)) byId(k).value = val;
  calculate();
}
byId('inputs').oninput = calculate;
byId('inputs').onsubmit = event => event.preventDefault();
byId('reset').onclick = resetPilot;
resetPilot();
