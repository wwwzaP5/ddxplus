"use strict";
const answers = MODEL.codes.map(() => null);
const elem = id => document.getElementById(id);

let activeCase = null;

function classify() {
  const scores = MODEL.p.map((row, i) => {
    let score = Math.log(MODEL.prior[i]);
    answers.forEach((value, j) => {
      if (value !== null) score += value ? Math.log(row[j]) : Math.log1p(-row[j]);
    });
    return score;
  });
  const max = Math.max(...scores);
  const weights = scores.map(score => Math.exp(score - max));
  const sum = weights.reduce((a,b) => a+b,0);
  return weights.map((weight,i) => ({i, prob:weight/sum, score:scores[i]})).sort((a,b) => b.prob-a.prob);
}
function formatProbability(prob) {
  if (prob > 0 && prob < 0.00005) return "<0.01%";
  if (prob < 1 && prob > 0.99995) return ">99.99%";
  return (100 * prob).toFixed(2) + "%";
}
function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
function render() {
  document.querySelectorAll(".choices button").forEach(button => {
    const value = answers[Number(button.dataset.j)];
    button.setAttribute("aria-pressed", (value===null?"u":String(+value)) === button.dataset.value);
  });
  const begin = performance.now();
  const ordered = classify();
  const elapsed = performance.now() - begin;
  const unknown = answers.filter(v => v === null).length;
  elem("trace").textContent = "枚举五类疾病，按界面顺序扫描证据。每类 " + (2**unknown).toLocaleString() +
    " 种未知组合按独立性消去。推理耗时 " + elapsed.toFixed(3) + " ms（浏览器计时）。";
  elem("nodes").replaceChildren(...MODEL.features.map((name,j)=>{
    const v=answers[j];
    return el("span", name + (v===null?" · ?":v?" · 有":" · 无"), v===null?"":"known");
  }));
  elem("scores").replaceChildren(...ordered.map(({i,score}) => {
    const row = el("div", undefined, "factor");
    row.append(el("span", MODEL.classes[i]), el("b", score.toFixed(5)));
    return row;
  }));
  const ref = elem("reference");
  ref.hidden = activeCase === null;
  ref.textContent = activeCase === null ? "" :
    "测试标签 " + MODEL.classes[activeCase.label] + " · 该类别中同一证据组合出现 " + activeCase.count + " 次";
  elem("count").textContent = "已观察 " + answers.filter(v => v!==null).length + " / 16 项";
  elem("ranks").replaceChildren(...ordered.map(({i,prob}) => {
    const box = el("div",undefined,"row");
    const label = el("div",undefined,"rank");
    label.append(el("span",MODEL.classes[i]), el("strong",formatProbability(prob)));
    const track=el("div",undefined,"track"), fill=el("div",undefined,"fill");
    fill.style.width=100*prob+"%";
    track.append(fill); box.append(label,track);
    return box;
  }));
  const [a,b] = ordered.map(item=>item.i);
  elem("pair").textContent = MODEL.classes[a]+" 相对 "+MODEL.classes[b]+" 的对数优势。正值支持前者，负值支持后者。";
  const factors=[["先验",Math.log(MODEL.prior[a]/MODEL.prior[b])]];
  answers.forEach((v,j)=>{
    if(v===null)return;
    const pa=MODEL.p[a][j], pb=MODEL.p[b][j];
    factors.push([MODEL.features[j]+(v?" · 有":" · 无"), Math.log(v?pa/pb:(1-pa)/(1-pb))]);
  });
  factors.push(["总对数优势",factors.reduce((sum, item)=>sum+item[1],0)]);
  elem("details").replaceChildren(...factors.map(([name,value])=>{
    const row=el("div",undefined,"factor");
    row.append(el("span",name),el("b",(value>=0?"+":"")+value.toFixed(3)));
    return row;
  }));
}
MODEL.features.forEach((feature,j)=>{
  const row=el("div",undefined,"line"), group=el("div",undefined,"choices");
  group.setAttribute("role","group");group.setAttribute("aria-label",feature);
  for(const [text,value,key] of [["未知",null,"u"],["有",true,"1"],["无",false,"0"]]){
    const btn=el("button",text);
    btn.dataset.value=key; btn.dataset.j=j;
    btn.onclick=()=>{answers[j]=value;clearCase();render()};
    group.append(btn);
  }
  row.append(el("span",feature),group);elem("features").append(row);
});
const select = elem("testcase");
select.append(new Option("选择一条测试用例", ""));
CASES.forEach((entry, i) => select.append(new Option((i + 1) + " · " + entry.tag, String(i))));
function clearCase() {
  activeCase = null;
  select.value = "";
}
select.onchange = () => {
  if (select.value === "") {
    clearCase();
  } else {
    activeCase = CASES[Number(select.value)];
    answers.fill(null);
    for (const j of activeCase.observed) answers[j] = true;
  }
  render();
};
elem("reset").onclick=()=>{answers.fill(null);clearCase();render()};
elem("sample").onclick=()=>{answers.fill(null);answers[2]=true;answers[3]=true;clearCase();render()};
elem("change").onclick=()=>{answers[1]=true;clearCase();render()};
render();
