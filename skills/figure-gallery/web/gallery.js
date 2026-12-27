'use strict'
const $ = id => document.getElementById(id)
const modal = $('overlay'), panel = $('panel'), picked = new Map()
const favorites = new Set(JSON.parse(localStorage.getItem('favorites') || '[]'))
let data, group='all', page=0, series='', requestId=0, debounce
const perPage=24
function el(tag,text='',cls=''){
  const node=document.createElement(tag)
  node.className=cls
  node.textContent=text
  return node
}
function box(cls,...nodes){
  const x=el('div','',cls)
  x.append(...nodes)
  return x
}
const row=(...nodes)=>box('row',...nodes)
const stack=(...nodes)=>box('stack',...nodes)
function err(e){
  const area=modal.open?$('error'):$('status')
  area.textContent=e.message
  area.scrollIntoView({block:'nearest'})
}
function button(text,action,cls=''){
  const b=el('button',text,cls)
  b.type='button'
  b.onclick=async()=>{try{await action()}catch(e){err(e)}}
  return b
}
function link(text,url,download=''){
  const a=el('a',text)
  a.href=url
  if(download)a.download=download
  else{a.target='_blank';a.rel='noreferrer'}
  return a
}
function input(label,value='',type='text'){
  const inp=el('input')
  inp.type=type
  if(type!=='file')inp.value=value
  inp.setAttribute('aria-label',label)
  return inp
}
function select(label,choices,current){
  const s=el('select')
  s.setAttribute('aria-label',label)
  for(const [value,name] of choices)s.add(new Option(name,value))
  if(current!==undefined)s.value=current
  return s
}
function field(label,control){
  const l=el('label',label)
  if(control.type==='checkbox'){l.className='check';l.prepend(control)}
  else l.append(control)
  return l
}
async function api(path,body){
  const reply=await fetch('/api/'+path,body?{method:'POST',headers:{'Content-Type':'application/json','X-Gallery':'1'},body:JSON.stringify(body)}:{})
  const result=await reply.json()
  if(!reply.ok)throw Error(result.error)
  return result
}
function open(title,content,compact=false){
  modal.classList.toggle('compact',compact)
  $('title').textContent=title
  $('error').textContent=''
  panel.replaceChildren(content)
  if(!modal.open)modal.showModal()
  modal.scrollTop=0
  $('close').focus()
}
$('close').onclick=()=>modal.close()
function asset(r,slot='image'){return '/asset/'+r.id+'/'+slot}
function image(r,lazy=false){
  const img=el('img')
  img.alt=r.title
  if(lazy)img.loading='lazy'
  img.src=asset(r)
  return img
}
function chooser(r){
  const b=button('对比',()=>{
    if(picked.has(r.id))picked.delete(r.id)
    else{
      if(picked.size>=4)throw Error('最多对比四张，请先取消一张。')
      picked.set(r.id,r)
    }
    sync()
  },'choose')
  b.dataset.id=r.id
  b.setAttribute('aria-label','对比 '+r.title)
  return b
}
function sync(){
  $('compare').textContent='对比与交接 ('+picked.size+')'
  for(const b of document.querySelectorAll('.choose')){
    const on=picked.has(b.dataset.id)
    b.textContent=on?'✓ 已选':'对比'
    b.setAttribute('aria-pressed',String(on))
  }
}
function heart(r){
  const b=button('',()=>{
    if(favorites.has(r.id))favorites.delete(r.id)
    else favorites.add(r.id)
    localStorage.setItem('favorites',JSON.stringify([...favorites]))
    update()
    if(group==='stars')render()
  },'heart')
  function update(){
    b.textContent=favorites.has(r.id)?'♥':'♡'
    b.setAttribute('aria-label',(favorites.has(r.id)?'取消收藏 ':'收藏 ')+r.title)
    b.setAttribute('aria-pressed',String(favorites.has(r.id)))
  }
  update()
  return b
}
function card(r){
  const c=el('article')
  const p=button('',()=>detail(r),'preview')
  p.append(image(r,true),el('strong',r.title))
  const info=[r.grade?r.id+' · '+r.grade:'',r.kind,r.featured?'精品':r.work?'作品':r.feedback?'已退回':'',r.duplicates?'另 '+r.duplicates.length+' 份':''].filter(Boolean)
  c.append(p,box('caption',el('small',info.join(' · ')),heart(r),button('偏好',()=>editPref(r)),chooser(r)))
  return c
}
function collections(){
  return {all:'全部图例',stars:'我的收藏',...data.packs,mine:'自有图稿',works:'本队作品',featured:'本队精品'}
}
function render(){
  const nav=$('collections')
  const scroll=nav.scrollLeft
  nav.replaceChildren()
  for(const [key,text] of Object.entries(collections())){
    if(key==='core'||key==='mine')nav.append(el('small',key==='core'?'图型与用途':'项目空间'))
    const b=button(text,()=>jump(key))
    b.setAttribute('aria-pressed',String(key===group))
    nav.append(b)
  }
  nav.scrollLeft=scroll
  $('heading').textContent=series?'版本 · '+series:collections()[group]
  $('grade').hidden=!['all','studies'].includes(group)
  const list=group==='stars'?data.items.filter(r=>favorites.has(r.id)):data.items
  $('amount').textContent=list.length+' 张'
  const hints=$('hints')
  hints.replaceChildren()
  if(group==='studies')hints.append(el('small','独立重绘，使用模拟数据。等级反映画法接近程度。'))
  else if(group==='mine'||group==='works'||group==='featured')hints.append(el('small','同一作品的不同试稿使用相同系列名。点开图稿可退回、收录或标为精品。'))
  else for(const term of ['预测区间','方案比较','敏感性分析','桑基图','流程图','热图']){
    hints.append(button(term,()=>{$('query').value=term;return load()}))
  }
  if(series)hints.append(button('查看全部图稿',()=>jump('mine')))
  const pages=Math.ceil(list.length/perPage)
  page=Math.max(0,Math.min(page,pages-1))
  $('grid').replaceChildren(...list.slice(page*perPage,(page+1)*perPage).map(card))
  if(!list.length){
    const placing=['mine','works','featured'].includes(group)
    const message=group==='featured'?'打开本队作品，选择「标为精品」。':group==='works'?'打开自有图稿，确认收录作品。':group==='stars'?'点图下方的心形图标即可收藏。':'没有符合条件的图例。'
    $('grid').append(box('stack empty',el('p',message),placing&&group==='mine'?button('导入图稿',add):button(placing?'查看自有图稿':'查看全部图例',()=>jump(placing?'mine':'all'))))
  }
  $('pager').replaceChildren()
  if(pages>1){
    const go=n=>{page=n;render();window.scrollTo(0,0)}
    const back=button('上一页',()=>go(page-1)),next=button('下一页',()=>go(page+1))
    back.disabled=page===0;next.disabled=page===pages-1
    $('pager').append(back,el('span',(page+1)+' / '+pages),next)
  }
  sync()
}
async function load(reset=true){
  const n=++requestId
  const params=new URLSearchParams({q:$('query').value,group:group==='stars'?'all':group,series,grade:$('grade').value})
  const incoming=await api('items?'+params)
  if(n!==requestId)return
  data=incoming
  for(const r of data.items)if(picked.has(r.id))picked.set(r.id,r)
  if(reset)page=0
  $('status').textContent=''
  render()
}
async function jump(key,version=''){
  group=key;series=version
  $('query').value='';$('grade').value=''
  modal.close()
  await load()
}
async function refresh(message){
  modal.close()
  await load(false)
  $('status').textContent=message
}
async function change(action,body,message){
  await api(action,{...body,confirm:true})
  await refresh(message)
}
function ask(btn,action){
  btn.replaceWith(button('确认'+btn.textContent,action,'primary'))
}
function detail(r){
  const links=row(link('打开原图',asset(r)))
  for(const slot of ['source','data'])if(r[slot]){
    const filename=r[slot].split('/').at(-1)
    links.append(link('下载 '+filename,asset(r,slot),filename))
  }
  const info=stack(el('small',[r.id,r.kind,r.series].filter(Boolean).join(' · ')),el('p',r.description),links)
  if(r.function)info.append(el('small','绘制函数  '+r.function+'()'))
  if(r.grade){
    const sources=row(link('查看论文出处',r.reference))
    if(r.upstream)sources.append(link('作者资料 · '+r.scope,r.upstream))
    info.append(sources,el('pre','python '+r.id+'.py --write-example demo.json\npython '+r.id+'.py --data demo.json --out out --format svg pdf png'))
  }else if(r.function){
    info.append(el('small','将两个文件放在同一目录，修改 data.json 中的 '+r.id+'。'),el('pre','python draw.py --only '+r.id+' --out out'))
  }
  if(r.duplicates){
    for(const id of r.duplicates)info.append(button('另一来源 · '+id,async()=>detail((await api('items?group=mine')).items.find(x=>x.id===id))))
  }
  info.append(row(chooser(r),button('偏好',()=>editPref(r)),button('交接此图',()=>compose([r]),'primary')))
  if(r.pack==='mine'){
    if(r.series)info.append(button('查看同系列版本',()=>jump('mine',r.series)))
    if(r.feedback)info.append(el('p','已退回 · '+r.feedback.axis+' · '+r.feedback.reason,'note'))
    else if(!r.work){
      const featured=input('同时标为本队精品','','checkbox')
      const save=button('收录作品',()=>ask(save,()=>change('publish',{id:r.id,featured:featured.checked},'已收录为本队作品')))
      info.append(field('同时标为本队精品',featured),row(button('退回修改',()=>review(r)),save))
    }else{
      const b=button(r.featured?'移出精品馆':'标为精品',()=>ask(b,()=>change('feature',{id:r.id,featured:!r.featured},'已更新精品标记，作品仍保留')))
      info.append(b)
    }
  }
  open(r.title,box('detail',linkImage(r),info))
  sync()
}
function linkImage(r){
  const a=link('',asset(r))
  a.append(image(r))
  return a
}
function forget(key,p){
  const b=button('撤销记录',()=>ask(b,()=>change('forget',{id:key,version:p.version},'已撤销这条团队偏好')))
  return b
}
function describe(p){
  return Object.entries(p.axes).map(([axis,v])=>[axis,v.value,v.note].filter(Boolean).join(' · ')).join(' / ')
}
async function preferences(){
  data.preferences=(await api('items?group=mine')).preferences
  const content=stack(el('p','同一项目库共用。收藏、交接和收录不改变推荐偏好。'))
  if(!Object.keys(data.preferences).length)content.append(el('p','在图例下方点击「偏好」，可逐项记录喜欢或避开的做法。','note'))
  for(const [key,p] of Object.entries(data.preferences)){
    const buttons=row(forget(key,p))
    if(!key.startsWith('review-'))buttons.prepend(button('修改',()=>editPref({id:key,title:p.title})))
    content.append(box('record',el('strong',p.title),el('p',describe(p)),buttons))
  }
  open('团队偏好',content,true)
}
async function editPref(r){
  const saved=(await api('items?group=mine')).preferences[r.id]
  const content=stack(el('p',r.title),el('small','只保存你明确选中的维度。下次检索和交接时生效。'))
  const fields=data.axes.map(axis=>{
    const value=select(axis+'偏好',[['','不记录'],['喜欢','喜欢'],['避开','避开']],saved?.axes[axis]?.value)
    const note=input(axis+'理由',saved?.axes[axis]?.note||'')
    note.maxLength=240;note.placeholder='理由（可选）'
    value.onchange=()=>note.disabled=!value.value
    value.onchange()
    content.append(box('pref',el('span',axis),value,note))
    return {axis,value,note}
  })
  const buttons=row(button('保存给全队',()=>{
    const axes={}
    for(const f of fields)if(f.value.value)axes[f.axis]={value:f.value.value,note:f.note.value}
    return change('prefer',{id:r.id,version:saved?.version,axes},'团队偏好已更新')
  },'primary'))
  if(saved)buttons.append(forget(r.id,saved))
  content.append(buttons)
  open('六维偏好',content,true)
}
function review(r){
  const axis=select('修改维度',data.axes.map(a=>[a,a])),reason=el('textarea')
  reason.maxLength=240
  const remember=input('记住退回意见','','checkbox')
  open('退回修改',stack(el('strong',r.title),field('修改维度',axis),field('具体改哪里',reason),
    field('让全队记住这条退回意见',remember),button('确认退回',()=>change('review',{
      id:r.id,axis:axis.value,reason:reason.value,remember:remember.checked
    },remember.checked?'已退回并记入团队偏好':'已退回，意见只随本系列保留'),'primary')),true)
}
function compose(items){
  if(!items.length)throw Error('先在图例下点「对比」，可选一至四张图。')
  const pair=box(items.length>1?'pair':'stack')
  const note=el('small','选择每个维度的参考图。可跳过不需要的维度，试稿也可以只作对照。')
  const content=stack(pair,note)
  for(const r of items){
    const card=box('record',linkImage(r),el('strong',r.title))
    if(r.feedback)card.append(el('small','已退回 · '+r.feedback.axis+' · '+r.feedback.reason))
    if(data.preferences[r.id])card.append(el('small',describe(data.preferences[r.id])))
    pair.append(card)
  }
  const controls=box('pair')
  const fields=data.axes.map(axis=>{
    const options=[['','跳过'],...items.map(r=>[r.id,r.title])]
    const control=select(axis,options,items.length===1?items[0].id:'')
    controls.append(field(axis,control))
    return [axis,control]
  })
  content.append(controls,row(button('保存交接',async()=>{
    const picks={}
    for(const [axis,control] of fields)if(control.value)(picks[control.value]??=[]).push(axis)
    const brief=await api('select',{picks})
    const summary=stack(el('p','已保存到当前项目库。绘图助手可在同一项目读取交接。下载包包含所选附件、相关团队偏好和退回意见，请核对后再分享。','note'))
    summary.append(row(button('下载交接包 ZIP',async()=>{
      const reply=await fetch('/api/archive',{method:'POST',headers:{'Content-Type':'application/json','X-Gallery':'1'},body:JSON.stringify({picks})})
      if(!reply.ok)throw Error((await reply.json()).error)
      const url=URL.createObjectURL(await reply.blob())
      link('',url,'figure-brief.zip').click()
      setTimeout(()=>URL.revokeObjectURL(url),30000)
    },'primary'),button('复制交接内容',async()=>{await navigator.clipboard.writeText(JSON.stringify(brief,null,2));summary.append(el('small','已复制'))})),el('pre',JSON.stringify(brief,null,2)))
    open('绘图交接',summary,true)
  },'primary'),button('清空对比',()=>{picked.clear();sync();modal.close()})))
  open('对比与交接',content,items.length===1)
}
async function encode(file){
  const bytes=new Uint8Array(await file.arrayBuffer())
  let binary=''
  for(let i=0;i<bytes.length;i+=32768)binary+=String.fromCharCode(...bytes.subarray(i,i+32768))
  return {name:file.name,bytes:btoa(binary)}
}
function add(){
  const content=stack(el('small','只保存到本机项目库。图片、源码和数据合计不超过 16 MiB，附件不会自动运行。'))
  const fields={},files={}
  for(const [key,label] of Object.entries({image:'预览图（必选）',source:'可编辑源码',data:'示例数据'})){
    const f=input(label,'','file')
    f.accept={image:'.svg,.png,.jpg,.jpeg,.webp',source:'.py,.r,.m,.jl,.js,.cjs,.ipynb,.tex,.svg,.dot,.drawio',data:'.csv,.tsv,.json'}[key]
    files[key]=f
    content.append(field(label,f))
  }
  for(const [key,label] of Object.entries({title:'图名',kind:'图型',series:'系列名（相同名称可对比版本）',tags:'关键词（空格分隔）',description:'说明'})){
    fields[key]=input(label);content.append(field(label,fields[key]))
  }
  files.image.onchange=()=>{if(!fields.title.value)fields.title.value=files.image.files[0]?.name.replace(/\.[^.]+$/,'')||''}
  const submit=button('导入图稿',async()=>{
    submit.disabled=true
    try{
      const body={files:{}}
      let size=0
      for(const [key,f] of Object.entries(files)){
        const file=f.files[0]
        if(!file)continue
        size+=file.size
        if(size>16*1024*1024)throw Error('附件过大，请减至 16 MiB 以内。')
        body.files[key]=await encode(file)
      }
      for(const [key,f] of Object.entries(fields))body[key]=f.value
      await api('add',body)
      await jump('mine')
    }finally{submit.disabled=false}
  },'primary')
  content.append(submit)
  open('导入图稿',content,true)
}
$('prefs').onclick=()=>preferences().catch(err)
$('compare').onclick=()=>{try{compose([...picked.values()])}catch(e){err(e)}}
$('add').onclick=add
$('query').oninput=()=>{clearTimeout(debounce);debounce=setTimeout(()=>load().catch(err),170)}
$('grade').onchange=()=>load().catch(err)
load().then(()=>{
  const id=location.hash.slice(1)
  if(!id)return
  const item=data.items.find(r=>r.id===id)
  if(item)detail(item)
  else if(collections()[id])return jump(id)
}).catch(err)
