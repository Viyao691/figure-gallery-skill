'use strict'

const $ = id => document.getElementById(id)
const icons = {
  book:'M12 6c-3-2-7-2-10-1v14c3-1 7-1 10 1 3-2 7-2 10-1V5c-3-1-7-1-10 1v14',
  search:'M17 10.5a7 7 0 1 0-14 0 7 7 0 0 0 14 0M15.5 15.5 21 21',
  github:'M9 21v-3.5c-3.9 1-3.9-2-5.5-2.5m11 6v-3.5a3.2 3.2 0 0 0-.9-2.3c3.2-.4 6.4-1.5 6.4-7A5 5 0 0 0 18.5 5 5 5 0 0 0 18 1.8L14.7 3a12 12 0 0 0-5.4 0L6 1.8A5 5 0 0 0 5.5 5 5 5 0 0 0 4 8.2c0 5.5 3 6.6 6.3 7A3.3 3.3 0 0 0 9 17.5',
  out:'M6 18 18 6M6 6h12v12',
  expand:'M9 3H3v6M21 9V3h-6M15 21h6v-6M3 15v6h6',
  close:'m6 6 12 12M6 18 18 6',
  compare:'M3 5h7v14H3zM14 5h7v14h-7z',
  check:'m4 12 5 5L20 6',
  download:'M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4',
  star:'M5 4q0-1 1-1h12q1 0 1 1v17l-7-4-7 4Z',
  single:'M3 3h18v7H3zM3 14h18v7H3z',
  dense:'M3 3h4v4H3zM10 3h4v4h-4zM17 3h4v4h-4zM3 10h4v4H3zM10 10h4v4h-4zM17 10h4v4h-4zM3 17h4v4H3zM10 17h4v4h-4zM17 17h4v4h-4z',
  all:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  decisions:'M3 6h12m4 0h2m-4-2a2 2 0 1 0 0 4 2 2 0 1 0 0-4M3 12h2m4 0h12M7 10a2 2 0 1 0 0 4 2 2 0 1 0 0-4M3 18h8m4 0h6m-8-2a2 2 0 1 0 0 4 2 2 0 1 0 0-4',
  copy:'M8 8h12v13H8zM4 15V3h12',
  back:'m14 6-6 6 6 6',
  next:'m10 6 6 6-6 6',
  code:'m7 6-5 6 5 6m10-12 5 6-5 6M14 3l-4 18'
}
function el(tag, text='', cls='') {
  const node=document.createElement(tag)
  node.className=cls
  node.textContent=text
  return node
}
function box(cls,...nodes) {
  const x=el('div','',cls)
  x.append(...nodes)
  return x
}
const row=(...nodes)=>box('row',...nodes)
const stack=(...nodes)=>box('stack',...nodes)
function icon(kind) {
  const i=el('i')
  i.dataset.icon=kind
  i.setAttribute('aria-hidden','true')
  // All paths are constants, never read from URL parameters, user storage or example metadata.
  i.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"><path d="'+icons[kind]+'"/></svg>'
  return i
}
document.querySelectorAll('i[data-icon]').forEach(i=>i.replaceWith(icon(i.dataset.icon)))
function label(n,text) {
  n.setAttribute('aria-label',text)
  n.title=text
  return n
}
function btn(text, action, cls='', symbol='') {
  const n=el('button',text,cls)
  n.type='button'
  n.onclick=action
  if(symbol)n.prepend(icon(symbol))
  return n
}
function link(text, url, cls='', symbol='', download='') {
  const n=el('a',text,cls)
  n.href=url
  if(symbol)n.prepend(icon(symbol))
  if(download)n.download=download
  else {n.target='_blank';n.rel='noopener noreferrer'}
  return n
}
function img(item,lazy=false) {
  const n=el('img')
  n.alt=item.title
  if(lazy)n.loading='lazy'
  n.src=photo(item)
  if(isM(item)&&!item.original&&!item.image)n.alt='同类模板 · '+related(item).title
  return n
}
const sections={all:'全部',mcm:'美赛优秀绘图',studies:'期刊科研绘图',original:'原创绘图模板'}
const types={statistics:'统计比较',trends:'趋势验证',spatial:'空间地图',graphs:'网络流程',mechanisms:'机理示意',decisions:'优化决策',layouts:'组合排版'}
const core={forecast:'trends',residuals:'trends',sensitivity:'decisions',workflow:'graphs'}
const grades={A:'风格接近',B:'部分接近',C:'构图参考',D:'素材示意'}
const axisNames=['整体风格','配色','排版布局','字体','线条细节','插画元素']
const picks=['M03885','N170','stat-ridges','forecast','M05886','N119','M00177','graph-directed','N61','N112','M08490','geo-topography','M09155','N31','stat-hexbin','N20','M06026','stat-waterfall','M02169','N183','stat-pca','M00389','layout-schedule','M03862']
const catalog=globalThis.GALLERY||[]
const byId=new Map(catalog.map(item=>[item.id,item]))
const isM=r=>r.pack==='mcm'
const section=r=>isM(r)?'mcm':r.grade?'studies':'original'
const kind=r=>isM(r)||r.grade?r.kind:types[r.pack==='core'?(core[r.id]||'statistics'):r.pack]
const related=r=>r.method?byId.get(r.method):null
const photo=r=>r.original||r.image||related(r)?.image
const localEdition=catalog.some(r=>r.original)
const yearLabel=r=>r.year+' 年'+(r.problem?' '+r.problem+' 题':'')
const sourceLine=r=>[yearLabel(r),r.team?'队号 '+r.team:'',r.fig,'来源第 '+r.page+' 页'].filter(Boolean).join(' · ')
const resource=r=>r.original?'本地原图':r.zip?'独立示范':r.method?'同类模板':'图目'
const dialog=$('view')
let tab='all',favoritesOnly=false,page=1,opener=null,toastTimer
let browsing=[]
const perPage=24
const chosen=new Set()
let saved=new Set()
try {
  const stored=JSON.parse(localStorage.getItem('figure-gallery.starred')||'[]')
  if(Array.isArray(stored))saved=new Set(stored.filter(id=>byId.has(id)))
} catch {}
const orderMap=new Map(picks.map((id,i)=>[id,i]))
const grouped=new Map()
for(const r of catalog) {
  if(orderMap.has(r.id))continue
  // Diversify by chart category or reference method, keeping identical samples apart.
  const key=isM(r)?(r.original?r.kind:r.method||'index'):r.pack
  if(!grouped.has(key))grouped.set(key,[])
  grouped.get(key).push(r)
}
let group=0
for(const items of grouped.values()) {
  items.forEach((r,i)=>{
    const tier=!photo(r)?200000:isM(r)&&!r.original&&!r.image?10000:100
    orderMap.set(r.id,tier+group+i*grouped.size)
  })
  group++
}
const fold=str=>str.normalize('NFKC').toLowerCase().trim()
const words=new Map(catalog.map(r=>[r.id,fold([r.id,r.title,r.kind,kind(r),...(r.tags||[]),sections[section(r)],
  r.journal,r.team,r.year,r.year&&r.year+'年',r.problem&&r.problem+'题',r.year&&r.year+r.problem,
  r.purpose,r.fig,r.part,r.grade?'':r.description].filter(Boolean).join(' '))]))
const synonyms=[
  ['forecast','预测','预报'],['置信','区间','不确定性','误差棒'],['空间','地理','地图','map'],
  ['关联','相关','散点','回归'],['方案','对照','差异','比较','差值'],['流程','框架','workflow'],
  ['网络','network'],['热图','热力图','heatmap'],['桑基','sankey','流向'],['分布','密度','直方','箱线'],
  ['敏感性','龙卷风','参数变化','sensitivity'],['布局','排版','面板'],['柱状','柱形','条形']
]
function rank(r,q) {
  if(!q)return 1
  const id=fold(r.id)
  if(id===q||fold(r.title)===q)return 999
  if(/^[nsm]\d+$/.test(q))return 0
  if(/^\d{5}$/.test(q)&&id==='m'+q)return 999
  if(id.startsWith(q))return 80
  const text=words.get(r.id)
  if(text.includes(q))return fold(r.title).includes(q)?90:60
  const parts=q.split(/\s+/).filter(Boolean)
  if(parts.length>1&&parts.every(term=>text.includes(term)))return 55
  if(/\d/.test(q)||parts.length>1)return 0
  let score=0
  if(/[\u3400-\u9fff]/.test(q)) {
    for(let i=0;i<q.length-1;i++)if(text.includes(q.slice(i,i+2)))score+=3
  }
  for(const group of synonyms)if(group.some(t=>q.includes(t))&&group.some(t=>text.includes(t)))score+=2
  return Math.min(45,score)
}
const filtersByTab={all:[],mcm:['year','problem','kind','purpose','material'],studies:['journal','kind'],original:['kind']}
const facetTitles={year:'全部年份',problem:'全部题号',kind:'全部图型',purpose:'建模用途',journal:'全部期刊',material:'全部资源'}
const collator=new Intl.Collator('zh-CN',{numeric:true})
function setupFacets() {
  const rows=catalog.filter(r=>section(r)===tab)
  $('facets').hidden=!filtersByTab[tab].length
  for(const [k,title] of Object.entries(facetTitles)) {
    const control=$(k)
    control.replaceChildren(new Option(title,''))
    control.hidden=!filtersByTab[tab].includes(k)
    if(control.hidden)continue
    if(k==='material') {
      for(const [v,t] of [['demo','独立示范'],['method','有同类模板'],['record','仅有图目']]) {
        if(v!=='record'||!localEdition)control.add(new Option(t,v))
      }
      if(localEdition)control.add(new Option('有六维提示','tips'))
    } else {
      const values=[...new Set(rows.map(r=>k==='kind'?kind(r):r[k]).filter(Boolean))].sort(collator.compare)
      if(k==='year')values.reverse()
      for(const v of values)control.add(new Option(k==='problem'?v+' 题':k==='year'?v+' 年':v,v))
    }
  }
}
function results() {
  const q=fold($('q').value).slice(0,100).replace(/^#([msn]\d+)$/,'$1')
  const sorted=[]
  const facets=filtersByTab[tab].map(k=>[k,$(k).value]).filter(([,value])=>value)
  const grade=$('grade').value
  for(const r of catalog) {
    if(favoritesOnly&&!saved.has(r.id))continue
    if(tab!=='all'&&section(r)!==tab)continue
    if(grade&&r.grade!==grade)continue
    if(facets.some(([k,v])=>{
      if(k==='material')return v==='demo'?!r.zip:v==='method'?!r.method:v==='tips'?!r.tips:!!photo(r)
      return v!==(k==='kind'?kind(r):r[k])
    }))continue
    const score=rank(r,q)
    if(score)sorted.push({r,score})
  }
  const order=$('order').value
  sorted.sort((a,b)=>{
    if(order)return collator.compare(a.r[order],b.r[order])
    return b.score-a.score||orderMap.get(a.r.id)-orderMap.get(b.r.id)
  })
  return sorted.map(x=>x.r)
}
function notify(text) {
  const host=$('toast')
  if(dialog.open)dialog.append(host)
  else document.body.append(host)
  host.textContent=text
  host.hidden=false
  clearTimeout(toastTimer)
  toastTimer=setTimeout(()=>host.hidden=true,2600)
}
function star(r) {
  const b=btn('',()=>{
    if(saved.has(r.id))saved.delete(r.id)
    else saved.add(r.id)
    try {localStorage.setItem('figure-gallery.starred',JSON.stringify([...saved]))}
    catch {notify('浏览器未允许保存，收藏仅在此页面有效。')}
    if(favoritesOnly)render()
    sync()
  },'icon star','star')
  b.dataset.id=r.id
  return b
}
function pick(r) {
  const b=btn('',()=>{
    if(chosen.has(r.id))chosen.delete(r.id)
    else if(chosen.size<4)chosen.add(r.id)
    else return notify('最多对比 4 张，请先移除一张。')
    sync()
  },'icon pick','compare')
  b.dataset.id=r.id
  return b
}
function download(r,minimal=false) {
  const title='下载 '+r.title+(isM(r)?' 独立示范源码包':' 源码包')
  const a=link(minimal?'':isM(r)?'下载独立示范':'下载源码包',r.zip,minimal?'icon download':'primary','download',r.id+'.zip')
  return minimal?label(a,title):a
}
function sync() {
  $('starcount').textContent=saved.size||''
  $('ncompare').textContent=chosen.size||''
  $('compare').classList.toggle('engaged',chosen.size>0)
  for(const b of document.querySelectorAll('.star,.pick')) {
    const useStar=b.classList.contains('star'), id=b.dataset.id
    const active=(useStar?saved:chosen).has(id)
    b.setAttribute('aria-pressed',String(active))
    label(b,(useStar?(active?'取消收藏':'收藏'):(active?'移出对比':'加入对比'))+' '+byId.get(id).title)
  }
  const tray=$('tray')
  tray.hidden=!chosen.size
  tray.replaceChildren()
  for(const id of chosen) {
    const item=byId.get(id)
    const b=btn('',()=>{chosen.delete(id);sync()},'thumb')
    b.append(img(item),icon('close'))
    tray.append(label(b,'移除 '+item.title))
  }
  tray.append(el('span','已选 '+chosen.size+'/4'),btn('查看对比',compare,'action'),
    label(btn('',()=>{chosen.clear();sync()},'icon','close'),'清空对比'))
}
function meta(r) {
  const m=box('meta')
  if(isM(r))m.append(el('span',yearLabel(r)),el('span',r.id),el('span',resource(r)))
  else if(r.grade)m.append(el('span',r.journal||'期刊重绘'),el('span',r.id+' · '+r.grade+' 级'))
  else m.append(el('span',kind(r)),el('span','SVG 模板'))
  return m
}
function card(r,index,asEntry=false) {
  const show=()=>openItem(r)
  const name=btn(r.title,show,'title')
  name.title=r.title
  if(!photo(r)||asEntry) {
    const line=el('article','','entry')
    line.append(box('entry-source',el('strong',yearLabel(r)),el('span',r.id)),
      box('entry-main',name,el('span',[r.team?'队号 '+r.team:'',r.fig,'来源第 '+r.page+' 页'].filter(Boolean).join(' · '),'meta')),
      box('entry-kind',el('span',r.kind),el('span',asEntry?'有同类模板':r.purpose,'meta')),row(star(r),label(btn('',show,'icon','next'),'查看图目 '+r.id)))
    return line
  }
  const root=el('article','','card')
  const preview=link('', '#'+r.id,'preview')
  preview.removeAttribute('target')
  preview.onclick=e=>{if(!e.ctrlKey&&!e.metaKey){e.preventDefault();show()}}
  const expand=icon('expand')
  expand.className='extend'
  preview.append(img(r,index>=6),expand)
  const proxy=isM(r)&&!r.image&&!r.original
  if(proxy)preview.append(el('span','同类模板','sample-note'))
  label(preview,'查看 '+r.title+(proxy?' 的同类模板':''))
  const actions=row(star(r))
  if(!proxy)actions.append(pick(r))
  if(r.zip)actions.append(download(r,true))
  else if(proxy)actions.append(label(btn('',show,'icon','next'),'查看图目与模板 '+r.id))
  root.append(preview,box('card-body',box('',name,meta(r)),actions))
  return root
}
for(const [name,title] of Object.entries(sections)) {
  if(name==='mcm'&&!catalog.some(isM))continue
  const b=btn(title,()=>switchTab(name))
  b.dataset.tab=name
  $('category').append(b)
}
function switchTab(name) {
  tab=name
  $('grade').value=''
  page=1
  setupFacets()
  render()
}
for(const opt of [...$('grade').options])if(opt.value&&!catalog.some(r=>r.grade===opt.value))opt.remove()
function reset(only=false) {
  favoritesOnly=only
  $('q').value=$('order').value=''
  switchTab('all')
}
function clearFilters() {
  $('q').value=$('order').value=$('grade').value=''
  for(const k of filtersByTab[tab])$(k).value=''
  page=1
  render()
}
$('clear').onclick=clearFilters
$('facets').onchange=()=>{page=1;render()}
function render() {
  const list=results()
  browsing=list
  const total=Math.ceil(list.length/perPage)
  page=Math.max(1,Math.min(total,page))
  $('browse').setAttribute('aria-pressed',String(!favoritesOnly))
  $('saved').setAttribute('aria-pressed',String(favoritesOnly))
  $('title').textContent=favoritesOnly?'我的收藏':'探索科研图例'
  $('lead').hidden=!favoritesOnly
  $('grade-label').hidden=tab!=='all'&&tab!=='studies'
  for(const b of $('category').children)b.setAttribute('aria-pressed',String(b.dataset.tab===tab))
  const g=$('grade').value
  const count=Number(!!g)+Number(!!$('order').value)
  $('active-count').textContent=count||''
  const summary=$('summary')
  const filtered=!!(count||$('q').value||filtersByTab[tab].some(k=>$(k).value))
  $('clear').hidden=!filtered
  summary.classList.toggle('visible',!!(tab!=='all'||filtered||favoritesOnly))
  summary.replaceChildren(el('strong',String(list.length)),el('span',tab==='mcm'?'条图目':'项'))
  if(g)summary.append(el('span',g+' 级 · '+grades[g],'applied'))
  if($('order').value)summary.append(el('span',$('order').selectedOptions[0].text,'applied'))
  if(filtered&&tab==='all')summary.append(btn('清除筛选',clearFilters))
  if(tab==='mcm') {
    const hint=localEdition?'原图仅供本机查看':'仅展示自编画法，原图请查论文'
    summary.append(el('span',hint,'mcm-hint'))
  }
  const start=(page-1)*perPage
  const slice=list.slice(start,start+perPage)
  // A template can match several papers. Show it once per page and keep all citations.
  const seen=new Set()
  const cards=slice.map((r,i)=>{
    const duplicate=r.method&&!r.original&&!r.image&&seen.has(r.method)
    if(r.method&&!r.original&&!r.image)seen.add(r.method)
    return card(r,i,duplicate)
  })
  $('grid').replaceChildren(...cards)
  $('grid').classList.toggle('has-entries',cards.some(node=>node.classList.contains('entry')))
  document.querySelector('.density').hidden=slice.length>0&&slice.every(r=>!photo(r))
  if(!list.length) {
    const stars=favoritesOnly&&!saved.size
    const title=!catalog.length?'图例目录没有加载':stars?'还没有收藏图例':'没有找到对应图例'
    const msg=!catalog.length?'请确认 catalog.js 和网页文件位于同一目录。':stars?'点图例下方的书签，稍后可以在这里继续查看。':'建议缩短关键词，或清除分类和等级限制。'
    $('grid').append(box('empty',el('h3',title),el('p',msg),btn('浏览全部图例',()=>reset(),'action')))
  }
  const pager=$('pages')
  pager.replaceChildren()
  if(total>1) {
    const go=n=>{page=n;render();$('grid').focus({preventScroll:true});$('category').parentElement.scrollIntoView({block:'start'})}
    const previous=label(btn('',()=>go(page-1),'','back'),'上一页')
    const next=label(btn('',()=>go(page+1),'','next'),'下一页')
    previous.disabled=page===1
    next.disabled=page===total
    pager.append(previous)
    let last=0
    for(let i=1;i<=total;i++) {
      if(i!==1&&i!==total&&Math.abs(i-page)>1)continue
      if(i-last>1)pager.append(el('span','…'))
      const b=label(btn(String(i),()=>go(i)),'第 '+i+' 页')
      if(i===page)b.setAttribute('aria-current','page')
      pager.append(b)
      last=i
    }
    pager.append(next)
  }
  sync()
}
function openDialog(title,body,compact=false) {
  $('filters').open=false
  $('steps').replaceChildren()
  $('dialog-title').textContent=title
  $('content').replaceChildren(body)
  dialog.classList.toggle('compact',compact)
  if(!dialog.open) {
    opener=document.activeElement
    dialog.showModal()
  }
  dialog.scrollTop=0
  $('close').focus({preventScroll:true})
  sync()
}
$('close').onclick=()=>dialog.close()
dialog.addEventListener('close',()=>{
  if(location.hash)history.replaceState(null,'',location.href.split('#')[0])
  if(opener?.isConnected)opener.focus({preventScroll:true})
})
function large(item) {
  const a=link('',photo(item),'large')
  a.append(img(item))
  return label(a,'在新标签页放大 '+item.title)
}
function commands(r) {
  if(isM(r))return 'python draw.py'
  return r.grade ? ['python -m pip install -r requirements.txt','python '+r.filename+' --write-example demo.json',
    'python '+r.filename+' --data demo.json --out output --format svg pdf png'].join('\n')
    :'python draw.py --only '+r.id+' --out output'
}
async function copy(text,success) {
  try {
    await navigator.clipboard.writeText(text)
    notify(success)
  } catch {
    const field=el('textarea')
    field.readOnly=true
    field.value=text
    field.rows=6
    label(field,'复制内容')
    $('content').append(field)
    field.focus()
    field.select()
    notify('请手动复制选中的内容')
  }
}
function sourcePanel(r,info) {
  const source=link('查看源码',r.source,'action','code')
  if(/^https?:$/.test(location.protocol)) {
    source.onclick=async event=>{
      if(event.ctrlKey||event.metaKey)return
      event.preventDefault()
      try {
        const resp=await fetch(r.source)
        if(!resp.ok)throw Error()
        const code=await resp.text()
        if(!dialog.open||!source.isConnected||location.hash!=='#'+r.id)return
        const view=el('pre',code,'source-view')
        view.tabIndex=0
        openDialog(r.filename+' · '+r.title,stack(row(btn('返回图例',()=>openItem(r),'action','back'),
          btn('复制代码',()=>copy(code,'已复制源码'),'action','copy'),download(r)),view))
      } catch {notify('暂时无法读取源码，可下载 ZIP 后查看。')}
    }
  }
  info.append(row(download(r),source),box('command-head',el('h3','解压后运行'),
    btn('复制命令',()=>copy(commands(r),'已复制运行命令'),'quiet','copy')),el('pre',commands(r)))
}
function regularBody(r) {
  const info=stack(row(meta(r),star(r),pick(r)))
  if(!r.grade)info.append(el('p',r.description))
  sourcePanel(r,info)
  if(r.grade) {
    info.append(el('p',r.kind+' · '+grades[r.grade]))
    info.append(el('p','图中使用模拟数据。替换 demo.json 中的示例值并核对各面板后，将 _demo 设为 false。'))
    const refs=row(link('论文出处',r.reference,'action','out'))
    if(r.upstream)refs.append(link('作者资料 · '+r.scope,r.upstream,'action','out'))
    info.append(refs)
  } else {
    info.append(el('p','使用 Python 3.10 或更新版本。编辑 data.json 中的 '+r.id+'，同时核对单位、图例与坐标轴。'))
    info.append(row(link('查看数据',r.data,'action','out'),el('span','函数 '+r.function+'()','meta')))
  }
  if(location.protocol!=='file:')info.append(row(btn('复制图例链接',()=>copy(location.href,'已复制图例链接'),'action','copy')))
  const figure=stack(large(r),el('span','点击图片放大  ·  '+(r.grade?'自编重绘脚本，使用模拟数据':'标准库模板，输出可编辑 SVG'),'meta'))
  return box('detail',figure,info)
}
const technique={
  '趋势验证':'确认横轴的时间间隔，把观测值、拟合线和预测区间分开标注。标出训练与检验的分界。',
  '统计比较':'使用一致的量纲、组序与比例。对照样本量，再选择分布图或均值加区间。',
  '优化决策':'先标出基准方案、参数范围与目标方向。比较不同方案时固定其他约束。',
  '空间地图':'先定坐标系、空间范围和单位。跨区域比较时共用色标，单独表示缺测值。',
  '机理示意':'区分对象、作用方向和边界条件。让图上的变量能在模型方程中逐项找到。',
  '流程框架':'按输入、处理、输出组织主路径。分支标明判断条件，反馈箭头标出停止条件。',
  '网络关系':'先说明节点和边的含义。用箭头表示方向，注明边宽对应的数值与单位。'
}
function mcmBody(r) {
  const actions=row(meta(r),star(r))
  if(r.image||r.original)actions.append(pick(r))
  const info=stack(actions,el('h3','论文定位'),el('p',sourceLine(r)))
  const hint=related(r)
  const figure=stack()
  if(r.original) {
    if(r.image)figure.classList.add('dual')
    figure.append(el('span','本地原图 · 点击放大','meta'),large(r))
  }
  if(r.image) {
    const view=Object.assign({},r,{original:null})
    figure.append(el('span','独立画法示范 · 使用模拟数据','meta'),large(view))
    info.append(el('p','示范程序演示绘图方法，不含论文作者的代码、数据或训练结果。'))
    sourcePanel(r,info)
    info.append(row(link('查看示例数据',r.data,'action','out')))
  } else if(!r.original) {
    info.append(el('p',hint?'此条展示同类模板，论文原图请按上方出处查阅。':'此条仅提供论文定位，暂无已复验的绘图程序。'))
  }
  if(hint) {
    if(!r.original&&!r.image)figure.append(large(hint),el('span','同类模板 · '+hint.title+' · 非论文原图','meta'))
    info.append(el('h3','可借鉴的画法'),el('p','按图目匹配「'+r.part+'」的通用模板，需自行核对数据口径和图形结构。'),
      row(btn('查看模板 · '+hint.title,()=>openTemplate(hint,r),'action','out')))
  }
  info.append(el('h3',r.kind+' · '+r.purpose),el('p',technique[r.kind]))
  if(r.tips) {
    const d=el('details','','tips')
    d.append(el('summary','六维读图提示 · 仅本地'))
    const notes=axisNames.filter(k=>r.tips[k]).map(k=>k+' · '+r.tips[k])
    for(const text of notes)d.append(el('p',text))
    d.append(btn('复制读图提示',()=>copy(notes.join('\n'),'已复制本地读图提示'),'quiet','copy'))
    info.append(d)
  }
  if(location.protocol!=='file:')info.append(row(btn('复制图目链接',()=>copy(location.href,'已复制图目链接'),'action','copy')))
  return figure.children.length?box('detail',figure,info):info
}
function openTemplate(t,origin) {
  openItem(t)
  $('content').prepend(btn('返回美赛图目 '+origin.id,()=>openItem(origin),'quiet return-link','back'))
}
function openItem(r) {
  if(location.hash!=='#'+r.id)history.replaceState(null,'','#'+r.id)
  document.title=r.title+' · 绘图例馆'
  const index=browsing.indexOf(r)
  const focusOn=document.activeElement?.id
  openDialog(r.title,isM(r)?mcmBody(r):regularBody(r),!photo(r))
  if(index>=0&&browsing.length>1) {
    for(const step of [-1,1]) {
      const other=browsing[index+step]
      const b=label(btn('',()=>openItem(other),'icon',step===1?'next':'back'),step===1?'下一张':'上一张')
      b.id=step===1?'forward':'previous'
      b.disabled=!other
      $('steps').append(b)
      if(b.id===focusOn&&!b.disabled)b.focus({preventScroll:true})
    }
  }
}
function compare() {
  if(!chosen.size) {
    notify('点击图例下的双框图标，选择 1 至 4 张图例。')
    return
  }
  const items=Array.from(chosen,id=>byId.get(id))
  const pair=box(items.length===1?'stack':'pair')
  for(const r of items) {
    const remove=btn('移除',()=>{
      chosen.delete(r.id)
      sync()
      if(chosen.size)compare()
      else dialog.close()
    },'action')
    pair.append(stack(large(r),el('h3',r.title),row(...(r.zip?[download(r)]:[]),remove)))
  }
  const axes=box('pair')
  const selects=axisNames.map(name=>{
    const control=label(el('select'),name)
    control.add(new Option('不指定',''))
    for(const r of items)control.add(new Option(r.title,r.id))
    if(items.length===1)control.value=items[0].id
    const l=el('label',name)
    l.append(control)
    axes.append(l)
    return [name,control]
  })
  const result=el('pre')
  result.hidden=true
  const make=()=>{
    const chosenAxes=selects.filter(([,s])=>s.value)
    const parts=chosenAxes.map(([name,s])=>{
      const r=byId.get(s.value)
      return name+'参考 '+s.value+'《'+r.title+'》'+(isM(r)?'（'+resource(r)+'）':'')
    })
    result.hidden=false
    if(!parts.length) {
      result.textContent='请先为至少一个维度选定参考图。'
      return
    }
    result.textContent='请用我提供的实际数据重新绘图，按以下分工借鉴画法。\n'+parts.join('\n')+
      '\n请保留可编辑源码和复现命令，核对单位、数值与标注。不要把示例数据用于研究结论。'
    result.scrollIntoView({block:'nearest'})
    copy(result.textContent,'已复制绘图要求')
  }
  axes.onchange=()=>{result.hidden=true}
  openDialog('对比图例',stack(pair,el('h3','组合参考'),el('p','为各个维度指定一张图，复制绘图要求后可交给绘图助手。'),
    axes,row(btn('复制绘图要求',make,'primary','copy'),btn('清空对比',()=>{chosen.clear();sync();dialog.close()},'action')),result),items.length===1)
}
function guide() {
  const studies=catalog.filter(r=>r.grade)
  const counts=Object.keys(grades).map(g=>g+' '+grades[g]+' '+studies.filter(r=>r.grade===g).length+' 张')
  openDialog('使用指南',stack(
    el('h3','按来源选图'),
    el('p','在美赛优秀绘图里，可以按年份、题号、图型和用途交叉检索。输入 M03885 或 2020 D题 传球 可直接找实例。用途按题名和图型归类，页码沿用来源文件，合订本页码可能不同于论文内页。'),
    el('p','独立示范使用合成数据重绘同一图型。同类模板只用来借鉴画法。只列出图目的记录保留出处和绘图建议。期刊图例可按刊名和等级筛选。'),
    el('h3','从要说明的结论出发'),
    el('p','想比较分布，试试「山脊图」或「箱线图」。想看预测是否可靠，试试「预测区间」。知道编号也可以直接输入 N31。'),
    el('p','按 / 键搜索。点开图例后，可用左右方向键切换，按 Esc 键关闭。'),
    el('h3','下载一张图的全部文件'),
    el('p','点击预览查看大图，或点下载箭头取得 ZIP。在新目录解压，先读 README.txt，再按说明运行。可在本机改数据，无需向网站提交研究资料。'),
    el('p',String(catalog.filter(r=>section(r)==='original').length)+' 张 SVG 模板使用 Python 标准库。'+studies.length+' 张期刊风格重绘脚本自带演示数据生成器，需安装包内列明的依赖。建议使用 Python 3.10 或更新版本。'),
    el('h3','读懂期刊重绘等级'),el('p',counts.join('，')+'。'),
    el('p','等级根据构图、配色、字体、线条、标注和信息密度评定。样图使用模拟数据。原始论文、作者程序与试验数据请从出处单独核对。'),
    el('p','网站与 GitHub 的本地 Skill 分别更新。复现当前预览时，请使用该图下载包里的源码。'),
    el('h3','收藏与对比'),
    el('p','书签保存在当前浏览器。在原图或自编示例上点击双框图标，选择最多 4 张图，按配色、布局等维度组合绘图要求。选图和对比无需登录。'),
    row(link('获取本地 Skill','https://github.com/Viyao691/figure-gallery-skill#安装-skill','action','out'),
      link('来源说明','NOTICE.txt','action'),link('MIT 许可','LICENSE.txt','action'))),true)
}
function route() {
  const key=location.hash.slice(1)
  if(Object.hasOwn(sections,key)){
    history.replaceState(null,'',location.href.split('#')[0])
    if(dialog.open)dialog.close()
    switchTab(key)
  } else if(byId.has(key))openItem(byId.get(key))
  else if(dialog.open)dialog.close()
}
const filters=$('filters')
function closeFilters() {
  filters.open=false
  filters.querySelector('summary').focus({preventScroll:true})
}
$('apply').onclick=closeFilters
$('reset-filter').onclick=()=>{
  $('order').value=$('grade').value=''
  page=1
  render()
}
for(const event of ['pointerdown','focusin'])document.addEventListener(event,e=>{
  if(!filters.contains(e.target))filters.open=false
})
function density(dense) {
  $('grid').classList.toggle('dense',dense)
  $('dense').setAttribute('aria-pressed',String(dense))
  $('roomy').setAttribute('aria-pressed',String(!dense))
  try {localStorage.setItem('figure-gallery.view',dense?'dense':'roomy')} catch {}
}
$('dense').onclick=()=>density(true)
$('roomy').onclick=()=>density(false)
try {if(localStorage.getItem('figure-gallery.view')==='dense')density(true)} catch {}
$('guide').onclick=guide
$('compare').onclick=compare
$('browse').onclick=()=>reset()
$('saved').onclick=()=>reset(!favoritesOnly)
document.querySelector('.logo').onclick=e=>{
  if(e.ctrlKey||e.metaKey)return
  e.preventDefault()
  reset()
  window.scrollTo(0,0)
}
const narrow=window.matchMedia('(max-width: 420px)')
const fullHint=$('q').placeholder
function setHint() {
  $('q').placeholder=narrow.matches?'搜图例、期刊或编号':fullHint
}
setHint()
narrow.addEventListener('change',setHint)
$('q').maxLength=100
$('q').oninput=()=>{page=1;render()}
$('order').onchange=$('grade').onchange=()=>{page=1;render()}
document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&filters.open)closeFilters()
  if(dialog.open&&!e.target.matches('input,textarea,select')&&!e.metaKey&&!e.ctrlKey&&!e.altKey&&!e.shiftKey) {
    if(e.key==='ArrowLeft')$('previous')?.click()
    if(e.key==='ArrowRight')$('forward')?.click()
  }
  if(e.key==='/'&&!dialog.open&&!e.metaKey&&!e.ctrlKey&&!e.altKey&&document.activeElement!==$('q')) {
    e.preventDefault()
    $('q').focus()
    $('q').select()
  }
})
dialog.addEventListener('close',()=>{document.title='绘图例馆 · Figure Gallery'})
window.addEventListener('hashchange',route)
setupFacets()
render()
route()


// Project a height field in rows, hiding rear strokes behind the nearer surface.
// The illustration is decorative, independent of the catalogue and drawn only on resize.
function drawTerrain() {
  const canvas=$('terrain')
  const ctx=canvas.getContext('2d')
  if(!ctx)return
  const scale=Math.min(3,Math.max(2,window.devicePixelRatio||1))
  const w=Math.round(canvas.clientWidth*scale),h=Math.round(canvas.clientHeight*scale)
  if(!w||!h||(w===canvas.width&&h===canvas.height))return
  canvas.width=w
  canvas.height=h
  ctx.setTransform(w/850,0,0,h/260,0,0)
  const circle=(x,y,r,color)=>{
    ctx.beginPath()
    ctx.arc(x,y,r,0,2*Math.PI)
    ctx.fillStyle=color
    ctx.fill()
  }
  for(let x=26;x<850;x+=21)for(let y=16;y<260;y+=21) {
    circle(x,y,.88,'rgba(31,120,207,'+Math.min(.22,x/950)+')')
  }
  function point(u,v) {
    const hill=(x,y,a,b)=>Math.exp(-(((u-x)/a)**2+((v-y)/b)**2))
    const z=155*hill(488,.37,111,.38)+91*hill(279,.62,100,.34)
      +85*hill(762,.58,151,.31)+47*hill(644,.93,110,.22)
      -31*hill(403,.77,102,.34)+15*Math.sin(u/62+v*4)
    const x=u+150*(.5-v)
    const shoulder=188*Math.max(0,1-x/248)**2
    return [x,142+132*v-z+shoulder]
  }
  const rows=66,cols=222
  let prev
  for(let i=0;i<=rows;i++) {
    const v=i/rows
    const points=Array.from({length:cols+1},(_,j)=>point(4.5*j,v))
    ctx.globalAlpha=.9
    ctx.beginPath()
    for(const p of points)ctx.lineTo(...p)
    ctx.lineTo(1050,360)
    ctx.lineTo(points[0][0],360)
    ctx.fillStyle='#eaf5ff'
    ctx.fill()
    ctx.globalAlpha=1
    if(prev) {
      ctx.beginPath()
      for(let j=0;j<=cols;j+=2) {
        ctx.moveTo(...prev[j])
        ctx.lineTo(...points[j])
      }
      ctx.strokeStyle='rgba(49,147,229,'+(.16+.25*v)+')'
      ctx.lineWidth=.72
      ctx.stroke()
    }
    ctx.beginPath()
    for(const p of points)ctx.lineTo(...p)
    ctx.strokeStyle='rgba(25,124,213,'+(.29+.51*Math.sin(v*2.45))+')'
    ctx.lineWidth=.93
    ctx.stroke()
    prev=points
  }
  for(const [x,y,to] of [[281,141,58],[548,66,16],[702,160,74]]) {
    ctx.beginPath()
    ctx.setLineDash([3,4])
    ctx.moveTo(x,y)
    ctx.lineTo(x,to)
    ctx.strokeStyle='#549de4'
    ctx.lineWidth=.9
    ctx.stroke()
    ctx.setLineDash([])
    circle(x,y,5.3,'#f6fbff')
    circle(x,y,3.3,'#1476d5')
    circle(x,to,2.1,'#318add')
  }
}
drawTerrain()
new ResizeObserver(drawTerrain).observe($('terrain'))
