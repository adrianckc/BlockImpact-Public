import {useState} from "react"
import {Context,Data,Translate} from "./client"

export function theme(tr:Translate){return {
 mark:"M16 2L28 7V15C28 22 22 27 16 30C10 27 4 22 4 15V7ZM10 16H22",
 eyebrow:tr("READ-ONLY CONTROL REVIEW","唯讀控制覆核"),title:tr("Historical impact","歷史影響評估"),review:tr("Impact","影響分析"),
 samples:["01 共用服務","02 精確網域","03 指標失效","04 範圍不完整","05 網段例外"]}}

function Scope({tr,report:r,data:c,time,update}:Context){
 const [kind,choose]=useState(c.indicator.kind),[value,name]=useState(c.indicator.value)
 const [sub,subs]=useState(!!c.indicator.subdomains),[days,move]=useState(c.review_days??0),[past,look]=useState(c.lookback_days??7)
 function replay(){
   update({...c,review_days:+days,lookback_days:+past,indicator:{...c.indicator,kind,value,subdomains:kind==="domain"&&sub}})
 }
 const valid=(v:any,a:number,b:number)=>v!==""&&Number.isInteger(+v)&&+v>=a&&+v<=b
 return <section className="plot scope"><h3>{tr("Test a scope","測試範圍")}</h3>
 <div className="bar"><select aria-label="Indicator type" value={kind} onChange={e=>choose(e.target.value)}><option value="ip">IP</option><option value="domain">{tr("Domain","網域")}</option></select>
 <input aria-label="Indicator" value={value} onChange={e=>name(e.target.value)} spellCheck={false}/></div>
 {kind==="domain"&&<label><input type="checkbox" checked={sub} onChange={e=>subs(e.target.checked)}/>{tr("Include subdomains","包括子網域")}</label>}
 <label className="between">{tr("History · days","歷史日數")}<input type="number" min="1" max="90" aria-label="Lookback days" value={past} onChange={e=>look(e.target.value)}/></label>
 <label className="between">{tr("Review ahead · days","覆核日推後天數")}<input type="number" min="0" max="365" aria-label="Advance days" value={days} onChange={e=>move(e.target.value)}/></label>
 <button className="primary" disabled={!valid(days,0,365)||!valid(past,1,90)||!value.trim()} onClick={replay}>{tr("Recalculate impact","重新計算影響")} →</button>
 <p>{tr("Review","覆核")} · {time(r.review)}<br/>{tr("Expires","到期")} · {time(r.expires)}<br/>{tr("Refresh by","更新期限")} · {time(r.freshness_deadline)}</p>
 <p>{tr("Changing a target reuses the same confidence and dates. Review timing never adds future traffic.","更換目標會沿用信心及日期設定。推後覆核日不會加入未來流量。")}</p></section>
}

export function Review(ctx:Context){
 const {tr,report:r,time,data:c}=ctx
 const [target,group]=useState("apps"),[selected,select]=useState("")
 const labels:Data={FUTURE:tr("Indicator not yet valid","指標尚未生效"),EXPIRED:tr("Indicator expired","指標已失效"),STALE:tr("Revalidate older intelligence","重新核實過時情報"),EXCEPTION:tr("Review active exceptions","覆核有效例外"),CRITICAL:tr("Critical dependencies observed","涉及關鍵依賴"),SHARED:tr("Multiple names on one address","同一位址涉及多個名稱"),PARTIAL:tr("History incomplete","歷史覆蓋不完整"),UNSCOPED:tr("Unassessable destinations","部分目的地無法評估"),INVENTORY:tr("Inventory incomplete","資產資料不完整"),CONFIDENCE:tr("Check threat confidence","核實情報信心"),DEPENDENCY:tr("Allowed traffic present","有獲准連線"),MANUAL:tr("Manual review only","只供人手覆核")}
 const rows=r[target],max=Math.max(1,...rows.map((x:Data)=>x.count))
 const found=rows.find((x:Data)=>x.id===selected)
 const matches=r.matches.filter((x:Data)=>!selected||x[target==="apps"?"app":"endpoint"]===selected)
 const critical=(row:Data)=>row.critical===true?tr("Critical","關鍵"):row.critical===false?tr("Standard","一般"):tr("Unlisted","未登記")
 const [page,next]=useState(0)
 return <>
 <div className="between topline"><div><h2 className="warn">{labels[r.disposition]}</h2><code>{c.indicator.value} · {time(r.start)} → {time(r.end)}</code></div><small>{tr("SIMULATION ONLY","只供模擬")}</small></div>
 <div className="metrics">{[tr("Allowed connections","獲准連線"),tr("Endpoints","端點"),tr("Applications","應用程式"),tr("Critical endpoints","關鍵端點")].map((k,i)=><div key={k}><b>{Object.values(r.metrics)[i] as number}</b>{k}</div>)}</div>
 <div className="split impact">
 <section className="plot"><div className="between"><h3>{tr("Observed dependencies","已觀察依賴")}</h3>
 <div className="switch">{["apps","assets"].map((k,i)=><button key={k} aria-pressed={target===k} onClick={()=>{group(k);select("");next(0)}}>{i?tr("Endpoints","端點"):tr("Applications","應用程式")}</button>)}</div></div>
 <p>{r.denied} {tr("denied","次被拒")} · {r.unknown} {tr("unassessable","次無法評估")} · {r.unattributed} {tr("without an application","次未標明應用程式")}</p>
 <div className="dependencies">{rows.map((v:Data)=><button key={v.id} aria-pressed={selected===v.id} onClick={()=>{select(selected===v.id?"":v.id);next(0)}}>
 <span><strong>{v.id}</strong><span className="muted">{v.owner||tr("No owner","未有負責人")}</span></span>
 <svg width="100%" height="13"><rect width="100%" height="13" rx="3" fill="#26384c"/><rect width={100*v.count/max+"%"} height="13" rx="3" fill={v.critical?"var(--accent)":"#7fcad9"}/></svg>
 <span><code>{v.count}</code><span className={v.critical?"warn":"muted"}>{critical(v)}</span></span></button>)}</div>
 {!rows.length&&<p>{tr("No matching allowed activity. Confirm export coverage before drawing conclusions.","沒有配對到獲准活動。請先核實匯出覆蓋範圍。")}</p>}
 <div className="bar flags">{r.flags.map((k:string)=><span key={k}>{labels[k]}</span>)}</div>
 {found&&<p>{found.id} · {found.count} {tr("allowed. Scroll to its records below.","次獲准。請查看下方紀錄。")}</p>}</section>
 <Scope {...ctx}/></div>
 <h2>{tr("Exception and infrastructure checks","例外與基礎設施覆核")}</h2>
 <div className="split"><div className="plot"><small>{tr("ACTIVE EXCEPTIONS","有效例外")} · {r.conflicts.length}</small>
 {r.conflicts.map((v:Data)=><p key={v.id}>{v.id} · {v.scope==="direct"?tr("Direct","直接"):tr("Associated","相關")} · {time(v.end)}</p>)}
 {!r.conflicts.length&&<p>{tr("No active match in the supplied exceptions.","已提供的例外中未有配對。")}</p>}</div>
 <div className="plot"><small>{tr("SHARED ADDRESS CLUES","共用位址線索")} · {r.shared.length}</small>
 {r.shared.map((v:Data)=><details key={v.ip}><summary>{v.ip} · {v.domains.length} {tr("names","個名稱")}</summary><p>{v.domains.join(" · ")}</p></details>)}
 <p>{tr("Historical names sharing an IP do not establish common ownership.","歷史上共用 IP 的名稱未必屬於同一擁有人。")}</p></div></div>
 <div className="between"><h2>{tr("Matched records","配對紀錄")} · {matches.length}</h2>
 {selected&&<button onClick={()=>{select("");next(0)}}>{tr("Clear filter","取消篩選")} · {selected} ×</button>}</div>
 <div className="scroll hits"><table><thead><tr>{[tr("Record","紀錄"),tr("Time","時間"),tr("Endpoint","端點"),tr("Application","應用程式"),tr("Observed result","當時結果"),tr("Count","次數")].map(k=><th key={k}>{k}</th>)}</tr></thead>
 <tbody>{matches.slice(page,page+12).map((v:Data)=><tr key={v.id}><td>{v.id}</td><td>{time(v.time)}</td><td>{v.endpoint}</td><td>{v.app||"—"}</td><td>{v.result==="allowed"?tr("Allowed","獲准"):tr("Denied","被拒")}</td><td>{v.count}</td></tr>)}</tbody></table></div>
 {matches.length>12&&<div className="bar"><button disabled={!page} onClick={()=>next(page-12)}>←</button>{page+1}–{Math.min(matches.length,page+12)} / {matches.length}<button disabled={page+12>=matches.length} onClick={()=>next(page+12)}>→</button></div>}
 <p>{tr("Only past allowed activity counts toward observed impact. A match does not establish business need or predict disruption. No enforcement is available.","只以過往獲准活動計算已觀察影響。配對無法證實業務需要或預測中斷。本工具不設封鎖功能。")}</p>
 </>
}
