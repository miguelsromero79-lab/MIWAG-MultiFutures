const $ = id => document.getElementById(id);
const token = document.querySelector('meta[name="miwag-token"]').content;
let data = null, folder = '', busy = false, completed = '', group = 'remes';
let rightVariable = '', rightHighlight = 0;
const selections = {remes: '', emissions: '', population: '', indicators: ''};
const indicatorNames = {
  'MAT|INC|HHY': 'HH income',
  'MAT|INC|HHY_VER': 'S80/S20 income share ratio',
  'MAT|INC|HHW': 'HH wealth',
  'MAT|JOB|EMP': 'Employment rate',
  'MAT|JOB|WAG_DEP': 'Low wages',
  'QLL|HEA|LEB': 'Life expectancy at birth',
  'QLL|HEA|MAD': 'Perceived health',
  'COM|WLB|OFF': 'Time off',
  'FUT|HUM|MOR': 'Infant mortality rate',
  'FUT|ECN|FIN': 'Financial net worth of the total economy',
};
const productNames = {
  pAGRI: 'Agricultural, forestry and fishing products',
  pALUM: 'Basic metals and foundry products, including aluminium, iron and steel, and other non-ferrous metals',
  pBIO: 'Biofuels and biogasification products, including charcoal and liquid biofuels',
  pCOA: 'Coal, lignite, peat and related products, including coke and petroleum coke',
  pDSL: 'Diesel (gas-diesel oil)',
  pEDU: 'Education services',
  pELEC: 'Electricity from thermal and renewable sources',
  pFAB: 'Food and beverages, including dairy products',
  pFIN: 'Financial intermediation services',
  pFRN: 'Furniture and other miscellaneous manufactured goods',
  pFRS: 'Clothing and fur apparel',
  pFUL: 'Other liquid petroleum fuels and light distillates, including aviation gasoline, jet fuel, kerosene, naphtha and white spirit',
  pGSL: 'Motor gasoline',
  pH2: 'Hydrogen',
  pHDT: 'Heavy fuel oil and other heavy petroleum products, including lubricants, bitumen and paraffin waxes',
  pHEA: 'Health and social work services',
  pHTL: 'Hotel and restaurant services',
  pHTWT: 'Steam and hot-water supply',
  pINDU: 'Other industrial products, including mined minerals and ores, other manufactured goods, construction products and services, ethane and unspecified petroleum products',
  pMAC: 'Machinery and equipment',
  pNG: 'Natural gas and other gaseous fuels, including refinery and industrial gases, LPG and biogas',
  pOIL: 'Crude oil, refinery feedstocks and other hydrocarbons',
  pREC: 'Printed matter and recorded media',
  pSERV: 'Other services, including wholesale and retail trade, business and public services, water supply and waste treatment',
  pSRE: 'Real estate services',
  pTRAN: 'Rail, other land, pipeline, sea, inland-waterway and air transport services',
  pTRDI: 'Electricity transmission, distribution and trade services',
  pTRU: 'Motor vehicles, trailers and semi-trailers',
};
function productName(label) {
  const code = label.split('|').find(part => part.startsWith('p'));
  return productNames[code === 'pHDI' ? 'pHDT' : code] || label;
}
const palette = ['#245F96', '#287D8E', '#526781', '#667C59', '#A17B45',
  '#746789', '#98676B', '#4F8580', '#637A9B', '#8A7968'];
function categoryColor(index, muted = false) {
  const base = palette[index % palette.length];
  const tint = muted ? .72 : Math.min(Math.floor(index / palette.length) * .18, .36);
  return '#' + [1, 3, 5].map(position => {
    const channel = parseInt(base.slice(position, position + 2), 16);
    return Math.round(channel + (255 - channel) * tint).toString(16).padStart(2, '0');
  }).join('');
}
const fmt = value => value == null ? '—' : Number(value).toLocaleString(undefined, {maximumSignificantDigits: 7});
async function api(path, body) {
  const response = await fetch(path, body === undefined ? {} : {method: 'POST',
    headers: {'Content-Type': 'application/json', 'X-MIWAG-Token': token}, body: JSON.stringify(body)});
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || 'Request failed');
  return result;
}
function message(text, state = 'error') {
  $('message').textContent = text; $('badge').textContent = state;
  $('badge').dataset.state = state;
}
function history(rows) {
  $('history').replaceChildren();
  for (const row of rows) {
    const tr = document.createElement('tr');
    for (const value of [row.index, row.tax, row.consumption, row.total]) {
      const td = document.createElement('td'); td.textContent = fmt(value); tr.append(td);
    }
    $('history').append(tr);
  }
  const last = rows.at(-1);
  if (last) { $('passes').textContent = last.index; $('error').textContent = fmt(last.total); }
}
function seriesOptions() {
  $('series').replaceChildren();
  data.series.forEach((row, index) => {
    const family = row.group === 'remes' && row.label.startsWith('Output|Emissions') ? 'emissions' : row.group;
    if (family === group && !(group === 'remes' && ['Consumption|Trade Surplus', 'Consumption|Net Saving'].includes(row.label)) && !row.label.startsWith('Consumption|Government|') && !row.label.startsWith('Consumption|Households|p')) $('series').add(new Option(group === 'indicators' ? indicatorNames[row.label] || row.label : group === 'emissions' ? productName(row.label) : row.label, index));
  });
  if ([...$('series').options].some(option => option.value === selections[group])) {
    $('series').value = selections[group];
  }
  plot();
}
function selectTab(tab) {
  group = tab.dataset.group;
  for (const button of document.querySelectorAll('[role=tab]')) {
    const selected = button === tab;
    button.setAttribute('aria-selected', String(selected)); button.tabIndex = selected ? 0 : -1;
  }
  const sources = group === 'sources';
  $('sources-panel').hidden = !sources;
  $('results').hidden = sources || !data;
  $('empty').hidden = sources || !!data;
  if (sources) return;
  $('result-panel').setAttribute('aria-labelledby', tab.id);
  $('series-label').textContent = group === 'indicators' ? 'Indicator' : group === 'population' ? 'Highlight population group' : group === 'emissions' ? 'Highlight category by pointer or selection (total shown separately)' : 'Variable';
  if (data) seriesOptions();
}
function svgNode(name, attributes, text) {
  const node = document.createElementNS('http://www.w3.org/2000/svg', name);
  for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
  if (text != null) node.textContent = text;
  return node;
}
function plot() {
  const row = data.series[Number($('series').value)];
  if (!row) return;
  $('education-panel').hidden = group !== 'population';
  $('chart-panels').classList.toggle('population-charts', group === 'population');
  $('right-control').hidden = group !== 'remes';
  $('right-legend').replaceChildren();
  $('pie-controls').hidden = true;
  $('breakdown-note').hidden = true;
  if (group === 'population') { plotPopulation(); return; }
  const economic = group === 'remes';
  const views = {...(data.breakdowns?.[row.label] || {})};
  if (row.label === 'Effective labor|Population') delete views.age;
  const households = economic && row.label === 'Consumption|Households';
  if (households && views.age?.length === 3) {
    const [young, working, older] = views.age;
    const workingPoints = new Map(working.points);
    views.age = [{label: 'Ages 0–64', points: young.points.map(([year, value]) =>
      [year, value + workingPoints.get(year)])}, older];
  }
  if (households) views.products = data.series.filter(r => r.group === 'remes' && r.label.startsWith('Consumption|Households|p'))
    .map(r => ({label: productName(r.label), points: r.points}));
  const government = economic && row.label === 'Consumption|Government';
  if (government) {
    views.category = [['HEA', 'Health'], ['EDU', 'Education'], ['OTH', 'Other spending']].flatMap(([code, name]) => {
      const category = data.series.find(r => r.group === 'remes' && r.label === `Consumption|Government|p${code}`);
      return category ? [{label: `${name} (${code})`, points: category.points}] : [];
    });
  }
  if (economic && rightVariable !== row.label) {
    rightVariable = row.label; rightHighlight = 0;
    const previous = $('right-view').value;
    $('right-view').replaceChildren(...(['GDP', 'Effective labor|Population'].includes(row.label) ? [] : [new Option('% of GDP', 'gdp')]), new Option('Average annual growth (5 years)', 'growth'));
    for (const [value, label] of [['products', 'By product'], ['category', 'By spending category'], ['age', 'By age group'], ['education', 'By education group']]) {
      if (views[value]) $('right-view').add(new Option(label, value));
    }
    if (row.label === 'Effective labor|Population' && views.education) $('right-view').value = 'education';
    else if ((households || government) && views.age) $('right-view').value = 'age';
    else if (households) $('right-view').value = 'products';
    else if (government) $('right-view').value = 'category';
    else if ([...$('right-view').options].some(option => option.value === previous)) $('right-view').value = previous;
  }
  const population = group === 'population';
  $('population-note').hidden = !population;
  const combined = population || (group === 'emissions' && row.label.startsWith('Output|Emissions|'));
  let layers = combined ? data.series.flatMap((r, index) =>
    (population ? r.group === 'population' : r.group === 'remes' && r.label.startsWith('Output|Emissions|')) && r.unit === row.unit
      ? [{...r, label: productName(r.label), index, points: r.points.filter(p => p.every(v => v != null && Number.isFinite(Number(v))))}] : []) : [];
  if (combined) {
    const total = new Map(population ? [] : data.series.find(r => r.group === 'remes' && r.label === 'Output|Emissions')?.points || []);
    const sums = new Map(), cumulative = new Map();
    for (const layer of layers) for (const [year, value] of layer.points) sums.set(year, (sums.get(year) || 0) + value);
    layers = layers.map(layer => {
      const lower = [], upper = [];
      for (const [year, value] of layer.points) {
        const sum = sums.get(year), target = total.get(year);
        // Reconcile only differences consistent with four-decimal export rounding.
        const scale = sum > 0 && Number.isFinite(target) && Math.abs(target - sum) <= (layers.length + 1) * .00005
          ? target / sum : 1;
        const base = cumulative.get(year) || 0;
        lower.push([year, base]); upper.push([year, base + value * scale]);
        cumulative.set(year, base + value * scale);
      }
      return {...layer, lower, upper};
    });
  }
  $('chart-title').textContent = population ? `Total population · ${row.label}` : group === 'emissions' ? `CO₂ emissions by category · ${row.label}` : row.label;
  const stock = row.label.startsWith('Debt|') || row.label.startsWith('Capital|');
  const indexed = group === 'indicators' && ['MAT|INC|HHY', 'MAT|INC|HHW', 'FUT|ECN|FIN'].includes(row.label);
  const base = indexed ? new Map(row.points).get(2015) : null;
  const unit = indexed ? 'Index (2015 = 100)' : row.label === 'Effective labor|Population' ? 'Effective units (billions)/year'
    : group === 'emissions' ? 'Million tonnes CO₂/year' : row.unit === 'billion EUR_2020/yr'
    ? (stock ? 'billion EUR (2020)' : 'billion EUR (2020)/year') : row.unit;
  const points = row.points.filter(p => p.every(v => v != null && Number.isFinite(Number(v))));
  const displayed = indexed ? (Number.isFinite(base) && base !== 0
    ? points.map(([year, value]) => [year, 100 * value / base]) : []) : points;
  const monetary = group === 'remes' && row.unit === 'billion EUR_2020/yr';
  const gdp = data.series.find(r => r.group === 'remes' && r.label === 'GDP' && r.unit === row.unit);
  const denominators = new Map(gdp ? gdp.points : []);
  const relative = monetary ? points.flatMap(([year, value]) => {
    const denominator = denominators.get(year);
    return Number.isFinite(denominator) && denominator > 0 ? [[year, 100 * value / denominator]] : [];
  }) : [];
  const growth = economic && $('right-view').value === 'growth';
  const paired = monetary || growth;
  const levels = new Map(row.points);
  const rates = growth ? row.points.flatMap(([year, value]) => {
    const start = levels.get(year - 5);
    const rate = start > 0 && value != null && value >= 0 ? 100 * ((value / start) ** (1 / 5) - 1) : NaN;
    return Number.isFinite(rate) ? [[year, rate]] : [];
  }) : [];
  $('relative-panel').hidden = !paired;
  $('chart-panels').classList.toggle('paired', paired);
  $('relative-header').hidden = !paired;
  drawChart($('chart'), displayed, unit, layers);
  const method = economic ? $('right-view').value : 'gdp';
  const contributions = views[method];
  if (government && (method === 'age' || method === 'education')) {
    $('breakdown-note').hidden = false;
    $('breakdown-note').textContent = 'OTH is allocated equally per person; HEA and EDU use model profiles.';
  }
  if (growth) {
    $('breakdown-note').hidden = false;
    $('breakdown-note').textContent = 'Bars show average annual compound growth over the preceding five years, labelled by ending year. Intervals with missing values, a nonpositive starting value or a negative ending value are unavailable.';
    drawChart($('chart-relative'), rates, '% per year', [], null, null, false, true);
  } else if (method === 'products' && contributions) {
    $('pie-controls').hidden = false;
    rightHighlight = Math.min(rightHighlight, contributions.length - 1);
    $('pie-product').replaceChildren();
    contributions.forEach((r, index) => $('pie-product').add(new Option(r.label, index)));
    $('pie-product').value = String(rightHighlight);
    drawPie(contributions);
  } else if (contributions) {
    const cumulative = new Map();
    const layers = contributions.map((r, index) => {
      const lower = [], upper = [];
      for (const [year, value] of r.points) {
        const base = cumulative.get(year) || 0;
        lower.push([year, base]); upper.push([year, base + value]);
        cumulative.set(year, base + value);
      }
      return {...r, index, lower, upper};
    });
    rightHighlight = Math.min(rightHighlight, layers.length - 1);
    const highlight = index => { rightHighlight = index; plot(); };
    drawChart($('chart-relative'), layers[rightHighlight].points, unit, layers, rightHighlight, highlight, true);
    contributions.forEach((r, index) => {
      const button = document.createElement('button'); button.type = 'button'; button.textContent = r.label;
      button.setAttribute('aria-pressed', String(index === rightHighlight));
      button.addEventListener('click', () => highlight(index)); $('right-legend').append(button);
    });
  } else { drawChart($('chart-relative'), relative, '% of GDP'); }
  $('values').replaceChildren();
  const ratios = new Map(growth ? rates : contributions ? contributions[rightHighlight].points : relative);
  $('relative-header').textContent = growth ? 'Average annual growth (%; previous 5 years)' : contributions ? contributions[rightHighlight].label : '% of GDP';
  for (const [year, value] of displayed) {
    const tr = document.createElement('tr');
    for (const v of paired ? [year, value, ratios.get(year)] : [year, value]) {
      const td = document.createElement('td'); td.textContent = fmt(v); tr.append(td);
    }
    $('values').append(tr);
  }
}
function drawPie(products) {
  const chart = $('chart-relative'), year = Number($('pie-year').value);
  $('pie-year-label').textContent = year;
  chart.replaceChildren(); chart.setAttribute('viewBox', '0 0 500 400');
  chart.append(svgNode('text', {id: 'chart-relative-axis', x: 250, y: 24, 'text-anchor': 'middle'}, `Household products · ${year}`));
  const slices = products.map(r => new Map(r.points).get(year));
  const total = slices.reduce((sum, value) => sum + value, 0);
  if (!slices.every(value => Number.isFinite(value) && value >= 0) || total <= 0) {
    chart.append(svgNode('text', {x: 250, y: 200, 'text-anchor': 'middle'}, 'No valid consumption data')); return;
  }
  let angle = -Math.PI / 2;
  slices.forEach((value, index) => {
    if (!value) return;
    const end = angle + 2 * Math.PI * value / total;
    const startPoint = [250 + 145 * Math.cos(angle), 190 + 145 * Math.sin(angle)];
    const endPoint = [250 + 145 * Math.cos(end), 190 + 145 * Math.sin(end)];
    const color = categoryColor(index);
    const path = value === total ? svgNode('circle', {cx: 250, cy: 190, r: 145, fill: color})
      : svgNode('path', {d: `M250,190 L${startPoint} A145,145 0 ${end - angle > Math.PI ? 1 : 0},1 ${endPoint} Z`, fill: color});
    path.setAttribute('opacity', index === rightHighlight ? 1 : .35);
    path.setAttribute('stroke', 'white'); path.setAttribute('stroke-width', 1);
    path.append(svgNode('title', {}, `${products[index].label}: ${fmt(value)} billion EUR (2020)/year · ${fmt(100 * value / total)}%`));
    const highlight = () => { if (rightHighlight !== index) { rightHighlight = index; plot(); } };
    path.addEventListener('pointermove', highlight); path.addEventListener('click', highlight); chart.append(path);
    angle = end;
  });
  chart.append(svgNode('text', {x: 250, y: 365, 'text-anchor': 'middle'}, products[rightHighlight].label));
  chart.append(svgNode('text', {x: 250, y: 391, 'text-anchor': 'middle'},
    `${fmt(slices[rightHighlight])} billion EUR · ${Number(100 * slices[rightHighlight] / total).toFixed(1)}%`));
}
function plotPopulation() {
  $('population-note').hidden = false;
  $('chart-title').textContent = 'Total population by employment, age and education';
  $('relative-panel').hidden = false;
  $('chart-panels').classList.toggle('paired', true);
  $('relative-header').hidden = true;
  const selected = Number($('series').value);
  for (const [view, id, title] of [['employment', 'chart', 'Employment'], ['age', 'chart-relative', 'Age groups'], ['education', 'chart-education', 'Education']]) {
    const cumulative = new Map();
    const layers = data.series.flatMap((row, index) => {
      if (row.group !== 'population' || row.view !== view) return [];
      const lower = [], upper = [];
      for (const [year, value] of row.points) {
        const base = cumulative.get(year) || 0;
        lower.push([year, base]); upper.push([year, base + value]); cumulative.set(year, base + value);
      }
      return [{...row, index, lower, upper}];
    });
    const active = layers.find(row => row.index === selected) || layers[0];
    drawChart($(id), active ? active.points : [], 'Million people', layers, active?.index);
    $(id).append(svgNode('text', {x: 385, y: 24, 'text-anchor': 'middle'}, title));
  }
  $('values').replaceChildren();
  const row = data.series[selected];
  $('chart-title').textContent += ` · ${row.label}`;
  for (const point of row.points) {
    const tr = document.createElement('tr');
    for (const value of point) { const td = document.createElement('td'); td.textContent = fmt(value); tr.append(td); }
    $('values').append(tr);
  }
}
function drawChart(chart, points, unit, layers = [], selected = Number($('series').value), onSelect = null, stacked = false, bars = false) {
  chart.replaceChildren();
  const height = group === 'population' ? 650 : 520;
  const bottom = height - 40, top = group === 'population' ? 35 : 25;
  chart.setAttribute('viewBox', `0 0 700 ${height}`);
  chart.append(svgNode('text', {id: chart.id + '-axis', transform: `translate(18 ${(top + bottom) / 2}) rotate(-90)`, 'text-anchor': 'middle'}, unit));
  const all = layers.length ? layers.flatMap(row => [...row.lower, ...row.upper]) : points;
  if (!all.length) {
    chart.append(svgNode('text', {x: 350, y: (top + bottom) / 2, 'text-anchor': 'middle'}, 'No data available'));
    return;
  }
  const ys = all.map(p => p[1]);
  const area = stacked || group === 'emissions' || group === 'population';
  const minimum = Math.min(0, ...ys), maximum = Math.max(0, ...ys);
  const fractional = bars || group === 'indicators' && ['MAT|JOB|WAG_DEP', 'MAT|JOB|EMP'].includes(data.series[Number($('series').value)]?.label);
  const targetStep = (maximum - minimum || 1) * 1.12 / 4;
  const tickUnit = fractional ? 10 ** Math.floor(Math.log10(targetStep)) : 1;
  const tickStep = Math.max(tickUnit, Math.ceil(targetStep / tickUnit) * tickUnit);
  const lo = Math.floor(minimum / tickStep) * tickStep;
  const hi = Math.max(lo + tickStep, Math.ceil(maximum * 1.12 / tickStep) * tickStep);
  const years = [...new Set(all.map(p => p[0]))].sort((a, b) => a - b);
  const first = years[0], last = years.at(-1);
  const x = year => bars ? 95 + (years.indexOf(year) + .5) / years.length * 580 : 95 + (year - first) / (last - first || 1) * 580;
  const y = value => bottom - (value - lo) / (hi - lo) * (bottom - top);
  for (let value = lo; value <= hi; value += tickStep) {
    chart.append(svgNode('line', {x1: 95, x2: 675, y1: y(value), y2: y(value), stroke: '#dedede'}));
    chart.append(svgNode('text', {x: 84, y: y(value) + 4, 'text-anchor': 'end'}, Number(value).toLocaleString(undefined, {maximumFractionDigits: fractional ? Math.max(0, -Math.floor(Math.log10(tickUnit))) : 0})));
  }
  if (bars) {
    const width = 580 / years.length * .7;
    for (const [year, value] of points) {
      const bar = svgNode('rect', {x: x(year) - width / 2, y: Math.min(y(0), y(value)), width, height: Math.abs(y(value) - y(0)), fill: '#599ad7'});
      bar.append(svgNode('title', {}, `${year - 5}–${year}: ${fmt(value)} ${unit}`));
      chart.append(bar);
    }
    years.forEach(year => chart.append(svgNode('text', {x: x(year), y: height - 14, 'text-anchor': 'middle'}, year)));
    return;
  }
  function line(values, label, selected, index, band = null) {
    const category = layers.findIndex(layer => layer.index === index);
    const color = band?.gray ? (selected ? '#777777' : '#cccccc') : category >= 0 ? categoryColor(category, !selected) : '#599ad7';
    if (!values.length) return;
    const plotted = band ? band.upper : values;
    const coordinates = plotted.map(p => `${x(p[0])},${y(p[1])}`).join(' ');
    const path = svgNode('polyline', {points: coordinates,
      fill: 'none', stroke: color, 'stroke-width': selected ? 3 : 1.5});
    path.append(svgNode('title', {}, label));
    function highlight() {
      if (onSelect) { if (index !== selected) onSelect(index); return; }
      if ($('series').value === String(index)) return;
      $('series').value = String(index); selections[group] = String(index); plot();
    }
    if (area) {
      const base = band ? [...band.lower].reverse().map(p => `${x(p[0])},${y(p[1])}`).join(' ')
        : `${x(values.at(-1)[0])},${y(0)} ${x(values[0][0])},${y(0)}`;
      const fill = svgNode('polygon', {points: `${coordinates} ${base}`,
        fill: color, 'fill-opacity': selected ? .95 : .35, stroke: 'none', 'pointer-events': selected ? 'none' : 'visiblePainted'});
      fill.append(svgNode('title', {}, label));
      if (index != null) { fill.addEventListener('pointermove', highlight); fill.addEventListener('click', highlight); }
      chart.append(fill);
    }
    if (index != null) {
      path.style.cursor = 'pointer'; path.addEventListener('click', highlight);
      path.addEventListener('pointermove', highlight);
    }
    chart.append(path);
    for (const [position, [year, value]] of values.entries()) {
      const dot = svgNode('circle', {cx: x(year), cy: y(plotted[position][1]), r: selected ? 3.5 : 2, fill: color});
      dot.append(svgNode('title', {}, `${label} · ${year}: ${fmt(value)} ${unit}`));
      if (index != null) { dot.style.cursor = 'pointer'; dot.addEventListener('click', highlight); dot.addEventListener('pointermove', highlight); }
      chart.append(dot);
    }
  }
  for (const layer of layers) {
    if (layer.index !== selected) line(layer.points, layer.label, false, layer.index, layer);
  }
  line(points, layers.length ? layers.find(layer => layer.index === selected).label : unit, true, layers.length ? selected : null, layers.find(layer => layer.index === selected));
  years.forEach((year, index) => {
    if (index % Math.ceil(years.length / 6) === 0) chart.append(svgNode('text', {x: x(year), y: height - 14, 'text-anchor': 'middle'}, year));
  });
}
async function results(name) {
  data = await api('/api/results?folder=' + encodeURIComponent(name)); folder = name;
  $('empty').hidden = true; $('results').hidden = false;
  $('tolerance').textContent = fmt(data.summary.tolerance); history(data.history);
  $('downloads').replaceChildren(); $('download-hint').textContent = 'Indicators and economics · Long / Wide CSV';
  for (const [directory, label] of [['indicators', 'Indocators'], ['remes', 'Economics']]) {
    for (const kind of ['Long', 'Wide']) {
      const file = data.files.find(file => file.startsWith(`${directory}/MIWAG_to_`) && file.includes('_wider') === (kind === 'Wide'));
      if (!file) continue;
      const name = `MIWAG ${label} ${kind}`;
      const link = document.createElement('a');
      link.textContent = name; link.title = `${name}.csv`;
      link.href = '/api/download?' + new URLSearchParams({folder, file});
      link.download = `${name}.csv`; $('downloads').append(link);
    }
  }
  selectTab(document.querySelector(`[data-group="${group}"]`));
}
function clearResults() {
  data = null; rightVariable = ''; $('results').hidden = true; $('empty').hidden = group === 'sources';
  $('downloads').replaceChildren(); $('download-hint').textContent = 'Available after a converged run.';
  $('passes').textContent = '—'; $('error').textContent = '—'; history([]);
}
async function start(path, body) {
  try {
    const state = await api(path, body);
    if (!data) clearResults();
    $('tolerance').textContent = '—';
    busy = true; $('run').disabled = true;
    message(state.message, state.status);
  } catch (error) { message(error.message); }
}
function closeTable(id) {
  $(id).open = false;
  $(id).querySelector('summary').focus();
}
$('values-close').addEventListener('click', () => closeTable('values-panel'));
$('history-close').addEventListener('click', () => closeTable('trace'));
document.addEventListener('keydown', event => {
  if (event.key !== 'Escape') return;
  for (const id of ['values-panel', 'trace']) {
    if ($(id).open) { event.preventDefault(); closeTable(id); }
  }
});
$('run-form').addEventListener('submit', event => {
  event.preventDefault(); start('/api/run', {});
});
$('pie-year').addEventListener('input', plot);
$('pie-product').addEventListener('change', () => { rightHighlight = Number($('pie-product').value); plot(); });
$('right-view').addEventListener('change', () => { rightHighlight = 0; plot(); });
$('series').addEventListener('change', () => { selections[group] = $('series').value; plot(); });
const tabs = [...document.querySelectorAll('[role=tab]')];
for (const tab of tabs) {
  tab.addEventListener('click', () => selectTab(tab));
  tab.addEventListener('keydown', event => {
    if (!['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(event.key)) return;
    event.preventDefault();
    const index = event.key === 'Home' ? 0 : event.key === 'End' ? tabs.length - 1
      : (tabs.indexOf(tab) + (event.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length;
    selectTab(tabs[index]); tabs[index].focus();
  });
}
async function poll() {
  try {
    const state = await api('/api/status'); busy = state.status === 'running';
    $('run').disabled = busy;
    if (state.status !== 'idle') {
      message(state.message, state.status); $('folder').textContent = state.folder || '';
      if (state.history.length) history(state.history);
    }
    if (state.folder && completed !== state.revision) {
      await results(state.folder); completed = state.revision;
    }
  } catch (error) { message(error.message + ' · Check that the local server is running.'); }
  setTimeout(poll, 2000);
}
poll();
