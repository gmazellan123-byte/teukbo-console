# 기상청 기후평년값(1991~2020) 순별 표에서 사업장 지역의 최고·최저기온만 정리합니다
import json,sys
from playwright.sync_api import sync_playwright
NAMES={'서울','인천','수원','용인','이동묵리','화성','평택','천안','아산','대전','세종','세종금남','청주','이천','보개','안성','오산','송탄','기흥구갈','처인역삼','향남','전의','고덕','성거'}
out={'cols':None,'rows':{},'all':{}}
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1300,'height':900});
    for q in range(4):
        try:g.goto('https://data.kma.go.kr/normals/table.do',timeout=60000,wait_until='domcontentloaded');g.wait_for_selector('select',timeout=20000);g.wait_for_timeout(8000);break
        except Exception as e:print('다시',q,str(e)[:80]);g.wait_for_timeout(5000)
    print(g.title(),g.evaluate("()=>[...document.querySelectorAll('select')].map(s=>s.id+' '+(s.offsetParent!==null)+' '+[...s.options].slice(0,12).map(o=>o.text).join('/')).join('\\n')"))
    def pick(text):
        g.evaluate("t=>{for(const s of document.querySelectorAll('select')){if(s.offsetParent===null)continue;const o=[...s.options].find(o=>o.text.trim()===t);if(o){s.value=o.value;s.dispatchEvent(new Event('change',{bubbles:true}));if(window.jQuery)jQuery(s).trigger('change');return}}}",text)
    READ="()=>{const h=[...document.querySelectorAll('table')].map(t=>[...t.rows].map(r=>[...r.cells].map(c=>c.innerText.trim())));return h.flat().filter(r=>r.length>=8&&/^\\d+$/.test(r[0])).map(r=>r.join('\\t')).join('\\n')}"
    pick('순별 평년값');g.wait_for_timeout(4000)
    for m in range(1,13):
        for k in ('상순','중순','하순'):
            pick(f'{m}월');g.wait_for_timeout(300);pick(k);g.wait_for_timeout(300)
            g.get_by_text('조회',exact=True).last.click();g.wait_for_timeout(2500)
            R=[l.split('\t') for l in (g.evaluate(READ) or '').split('\n') if l];lab=g.evaluate("()=>(document.body.innerText.match(/평년값: 30년[^\\n]*/)||[''])[0]")
            print(m,k,len(R),lab)
            if not out['all']:out['all']={r[0]:r[1] for r in R}
            out['rows'][f'{m}{k}']={'label':lab,'v':{r[0]:r[1:8] for r in R if r[1] in NAMES}}
    out['cols']=g.evaluate("()=>[...document.querySelectorAll('th')].map(x=>x.innerText.trim()).join('|')")
json.dump(out,open('/tmp/out/normals.json','w'),ensure_ascii=False)
