from pathlib import Path
from collections import Counter
from itertools import combinations
import random, time, html
import pandas as pd
import streamlit as st
import altair as alt

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title='LottoAnalyze V4.0 Member Beta',page_icon='📊',layout='wide')
import json
for name,default in [('language','English'),('appearance','Light')]:
    st.session_state.setdefault(name,default)
def persist_preference(name):
    st.session_state[name]=st.session_state['_pref_'+name]
lang=st.session_state.language
def t(zh,en): return zh if lang=='中文' else en
night=st.session_state.appearance=='Dark'
bg='#101827' if night else '#f7f9fc'; panel='#1e293b' if night else '#ffffff'; fg='#eef2ff' if night else '#172e60'; muted='#aab8cf' if night else '#64748b'
st.markdown(f"""<style>
.stApp {{background:{bg};color:{fg};color-scheme:{'dark' if night else 'light'}}}
[data-testid="stSidebar"] {{background:{panel};border-right:1px solid #94a3b533}}
.stApp h1,.stApp h2,.stApp h3,.stApp p,.stApp label,.stApp [data-testid="stMarkdownContainer"] {{color:{fg}}}
[data-testid="stMetric"] {{background:{panel};border:1px solid #94a3b533;border-radius:16px;padding:16px}}
[data-testid="stMetricValue"] {{color:{fg}}}
/* Explicit button contrast overrides global paragraph/Markdown colors. */
.stButton button,.stDownloadButton button {{border-radius:10px;font-weight:600}}
.stApp button[data-testid="stBaseButton-primary"] {{background:#142d59!important;border-color:#142d59!important;color:#ffffff!important}}
.stApp button[data-testid="stBaseButton-primary"] :is(p,span,div,[data-testid="stMarkdownContainer"]) {{color:#ffffff!important}}
.stApp button[data-testid="stBaseButton-primary"]:hover:not(:disabled) {{background:#244477!important;border-color:#244477!important}}
.stApp button[data-testid="stBaseButton-primary"]:disabled {{background:#64748b!important;border-color:#64748b!important;opacity:0.75}}
.stApp button[data-testid="stBaseButton-secondary"],.stApp button[data-testid="stBaseButton-secondary"] :is(p,span,div,[data-testid="stMarkdownContainer"]) {{color:{fg}!important}}
.stApp button[data-testid="stBaseButton-secondary"] {{background:{panel}!important;border-color:#94a3b5!important}}
.block-container {{max-width:1160px;padding-top:2rem;padding-bottom:3rem}}
.hero {{background:#142d59;color:white;border-radius:18px;padding:28px;margin-bottom:24px}}
.hero h1,.hero p {{color:white!important;margin:0 0 8px}}
.drawcard {{background:{panel};border:1px solid #94a3b533;border-radius:14px;padding:14px;margin:8px 0}}
.lotto-balls {{display:flex;align-items:center;justify-content:flex-start;gap:clamp(2px,0.8vw,6px);width:100%;max-width:100%;box-sizing:border-box;padding:4px 0 10px;min-width:0;line-height:1}}
.lotto-ball {{display:flex;align-items:center;justify-content:center;flex:0 1 38px;width:38px;min-width:0;max-width:38px;aspect-ratio:1 / 1;border-radius:50%;color:#fff!important;font-weight:700;font-size:clamp(10px,2.5vw,15px);line-height:1;box-sizing:border-box;font-variant-numeric:tabular-nums}}
.lotto-plus {{flex:0 0 auto;font-size:14px;font-weight:700;line-height:1;color:{muted}}}
.lotto-result {{background:{panel};border:1px solid #94a3b544;border-radius:14px;padding:16px 14px 12px;margin:4px 0 10px;box-sizing:border-box;min-width:0;overflow:hidden}}
.lotto-result-title {{font-size:16px;font-weight:700;margin-bottom:8px}}
.lotto-result-meta {{font-size:13px;color:{muted};margin-bottom:12px}}
@media(max-width:600px) {{.block-container {{padding:1rem}} .hero {{padding:18px}}}}

/* Keep native Streamlit surfaces consistent with the selected appearance. */
[data-testid="stHeader"], [data-testid="stAppViewContainer"], [data-testid="stMain"] {{background:{bg}!important;color:{fg}!important}}
[data-testid="stSidebarContent"], [data-testid="stExpander"] details, [data-testid="stExpander"] summary, [data-testid="stPopoverBody"], [data-testid="stDateInput"] input, [data-testid="stNumberInput"] input, [data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea, [data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="base-input"] {{background:{panel}!important;color:{fg}!important;border-color:#94a3b566!important}}
[data-baseweb="popover"], [data-baseweb="menu"], [role="listbox"], [role="option"] {{background:{panel}!important;color:{fg}!important}}
[data-testid="stAlert"], [data-testid="stAlert"] [role="alert"], [data-testid="stAlertContainer"], [data-testid="stAlert"] [data-baseweb="notification"] {{background:{panel}!important;color:{fg}!important;border-radius:10px}}
[data-testid="stAlert"] :is(p,span,li,div), [data-testid="stExpander"] summary :is(p,span), [data-baseweb="select"] :is(input,span), [role="option"] :is(div,span) {{color:{fg}!important}}
[data-testid="stAlert"] {{border:1px solid #64748b88;border-left:4px solid #10b981}}
[data-testid="stCaptionContainer"] p {{color:{muted}!important}}
[data-testid="stHeader"] button, [data-testid="stSidebar"] button, [data-testid="stExpander"] svg {{color:{fg}!important}}
[data-testid="stMarkdownContainer"] a {{color:{'#93c5fd' if night else '#2459a6'}!important}}
.la-table {{max-height:480px;overflow:auto;border:1px solid #64748b66;border-radius:10px;background:{panel};color:{fg};}}
.la-table table {{width:100%;border-collapse:collapse;background:{panel};color:{fg};font-size:14px;}}
.la-table th,.la-table td {{padding:9px 12px;border-bottom:1px solid #64748b44;text-align:left;white-space:nowrap;color:{fg}!important;background:{panel};}}
.la-table th {{position:sticky;top:0;background:{'#334155' if night else '#edf2f8'}!important;z-index:1;}}
.la-table tr:hover td {{background:{'#28364c' if night else '#f1f5f9'};}}
[data-testid="stVegaLiteChart"] {{background:{panel};border-radius:10px;}}
</style>""",unsafe_allow_html=True)
st.sidebar.image(str(ROOT/'logo.svg'),width=240)
st.sidebar.markdown('## LottoAnalyze')
st.sidebar.caption('Malaysia’s Smart Lotto Analytics Platform')
st.sidebar.link_button(t('会员登录 / 我的账户','Member Login / My Account'), 'https://lottosmartai.github.io/member.html', use_container_width=True)
st.sidebar.caption(t('独立会员测试中心 · 暂无付款或额度扣除','Separate member beta · No payments or quota deductions'))
GAMES={'Supreme Toto 6/58':58,'Power Toto 6/55':55,'Star Toto 6/50':50}
NUMS=[f'DrawnNo{i}' for i in range(1,7)]
@st.cache_data(max_entries=12,ttl=3600)
def load(raw,n):
    import io
    d=pd.read_csv(io.BytesIO(raw),dtype=str); d.columns=d.columns.str.strip()
    d['DrawDate']=pd.to_datetime(d.DrawDate,format='%Y%m%d',errors='raise')
    d[NUMS]=d[NUMS].astype(int)
    if d.empty or d.DrawNo.isna().any() or d.DrawNo.duplicated().any() or not d[NUMS].apply(lambda s:s.between(1,n)).all().all() or not d[NUMS].nunique(axis=1).eq(6).all(): raise ValueError('Invalid draw records')
    if n==50:
        b=d.BonusNo.astype(int)
        if not b.between(1,n).all() or d[NUMS].eq(b,axis=0).any().any(): raise ValueError('Invalid bonus')
    d=d.sort_values('DrawDate',ascending=False).reset_index(drop=True); d.attrs['limit']=n; return d

groups={'home':('首页','Home'),'results':('开奖结果','Draw Results'),'analytics':('数据分析','Analytics'),'studio':('号码工作室','Number Studio'),'tickets':('我的组合','My Tickets'),'settings':('设置','Settings')}
section=st.sidebar.radio(t('主菜单','MAIN MENU'),list(groups),format_func=lambda k:t(*groups[k]),key='main_section')
subs={'results':[('latest','最新开奖','Latest Results'),('history','历史开奖 / 查询','History / Search')],'analytics':[('freq','频率 / 热冷 / 遗漏','Frequency / Hot & Cold / Missing'),('pairs','对子 / 三数组合','Pair / Triple'),('trend','奇偶 / 大小 / 连号 / 和值','Odd / Even / High / Low / Sum'),('heat','历史热力图','Heatmap'),('back','历史回测','Backtesting')],'studio':[('smart','智能号码','Smart Number'),('random','随机号码','Random Number'),('favorite','收藏号码','Favorite Number')],'settings':[('preferences','偏好设置','Preferences'),('member','会员与账户','Membership & Account')]}
st.session_state.setdefault('selected_game',next(iter(GAMES)))
# Keep analytics independent from the number studio and other pages.
if section in ('analytics','results','studio'):
    state_key='game_for_'+section
    widget_key='_game_for_'+section
    st.session_state.setdefault(state_key,next(iter(GAMES)))
    st.session_state[widget_key]=st.session_state[state_key]
    def choose_page_game():
        st.session_state[state_key]=st.session_state[widget_key]
    st.radio(t('选择游戏','Select Game'),list(GAMES),key=widget_key,horizontal=True,on_change=choose_page_game)
    st.session_state.selected_game=st.session_state[state_key]
p=section
if section in subs:
    options=subs[section]; p=st.radio(t('选择功能','Choose a tool'),[x[0] for x in options],format_func=lambda k:next(t(z,e) for a,z,e in options if a==k),horizontal=True,key='sub_'+section)
game=st.session_state.selected_game; n=GAMES[game]
path=ROOT/'data'/f'Toto6{n}.txt'
try: d=load(path.read_bytes(),n)
except Exception: st.error(t('暂时无法读取数据，请联系支持。','Data temporarily unavailable. Please contact support.')); st.stop()
f=d
arr=f[NUMS]; counts=pd.Series(Counter(arr.to_numpy().ravel())).reindex(range(1,n+1),fill_value=0)
counts.index.name=t('号码','Number'); counts.name=t('次数','Count')
if p!='home':
    st.title(t(*groups[section]))
    if section in ('analytics','results','studio'): st.caption(game+' • '+t('历史统计，非预测工具','Historical statistics, not a prediction tool'))
def balls_html(nums,limit=None,bonus=None):
    color={50:'#2563eb',55:'#059669',58:'#7c3aed'}.get(limit or n,'#142d59')
    def ball(v,c): return f'<span class="lotto-ball" style="background:{c}">{int(v):02d}</span>'
    content=''.join(ball(v,color) for v in nums)
    if bonus is not None: content+='<span class="lotto-plus">+</span>'+ball(bonus,'#d97706')
    return '<div class="lotto-balls">'+content+'</div>'
def balls(nums,limit=None,bonus=None):
    st.markdown(balls_html(nums,limit,bonus),unsafe_allow_html=True)
def table(x):
    if night:
        # Canvas grids inherit the native Streamlit theme, not the session CSS.
        # Use escaped, scrollable HTML instead in dark mode.
        st.markdown('<div class="la-table">'+pd.DataFrame(x).to_html(index=False,escape=True,border=0)+'</div>',unsafe_allow_html=True)
    else:
        st.dataframe(x,hide_index=True,use_container_width=True)

def themed_chart(chart):
    grid='#475569' if night else '#e2e8f0'
    chart=(chart.configure(background=panel)
           .configure_view(stroke=None)
           .configure_axis(labelColor=fg,titleColor=fg,gridColor=grid,domainColor=grid,tickColor=grid)
           .configure_legend(labelColor=fg,titleColor=fg)
           .configure_title(color=fg))
    st.altair_chart(chart,theme=None,use_container_width=True)

def themed_bar(values):
    frame=values.to_frame() if isinstance(values,pd.Series) else values.copy()
    labels=[str(c) for c in frame.columns]
    rows=[{'x':str(index),'series':str(col),'count':float(value)}
          for col in frame.columns for index,value in frame[col].items() if pd.notna(value)]
    data=pd.DataFrame(rows,columns=['x','series','count'])
    x=alt.X('x:O',sort=[str(i) for i in frame.index],title=str(frame.index.name or t('类别','Category')))
    y=alt.Y('count:Q',title=t('次数','Count'))
    chart=alt.Chart(data).mark_bar(color='#60a5fa' if night else '#2563eb').encode(x=x,y=y,tooltip=['x','series','count'])
    if len(labels)>1:
        chart=chart.encode(color=alt.Color('series:N',title=None,scale=alt.Scale(range=['#60a5fa','#34d399','#c084fc'])),xOffset='series:N')
    themed_chart(chart.properties(height=300))
if p in ('home','latest'):
    if p=='home': st.markdown('<div class="hero"><small>MALAYSIA LOTTO ANALYTICS</small><h1>'+t('智能分析，深入探索。','Analyze Smarter. Explore Deeper.')+'</h1><p>'+t('历史数据 · 高级统计 · 号码分析','Historical Data. Advanced Statistics. Number Insights.')+'</p></div>',unsafe_allow_html=True)
    st.subheader(t('最近记录的开奖结果','Latest recorded results'))
    st.caption(t('历史文件快照；尚无实时同步。','Historical file snapshot; live sync is not connected.'))
    if st.button(t('刷新开奖结果','Refresh Results'),key='refresh_results'): st.rerun()
    for g,limit in GAMES.items():
        dd=load((ROOT/'data'/f'Toto6{limit}.txt').read_bytes(),limit); r=dd.iloc[0]
        color={50:'#2563eb',55:'#059669',58:'#7c3aed'}[limit]
        meta=html.escape(f'{r.DrawDate:%Y-%m-%d} · {r.DrawNo[:4]}/{r.DrawNo[4:]}')
        st.markdown(f'<div class="lotto-result"><div class="lotto-result-title" style="color:{color}">{g}</div><div class="lotto-result-meta">{meta}</div>'+balls_html(r[NUMS],limit,bonus=r.BonusNo if limit==50 else None)+'</div>',unsafe_allow_html=True)
elif p=='freq':
    themed_bar(counts); gaps={v:next((i for i,row in enumerate(d[NUMS].to_numpy()) if v in row),len(d)) for v in range(1,n+1)}
    a,b=st.columns(2)
    with a: st.subheader(t('热门','Hot')); table(counts.sort_values(ascending=False).head(10).reset_index())
    with b: st.subheader(t('冷门','Cold')); table(counts.sort_values().head(10).reset_index())
    st.subheader(t('遗漏期数（全部历史，未出现为下限）','Draws since last seen (all history; unseen is lower bound)'))
    table(pd.DataFrame(sorted(gaps.items(),key=lambda x:-x[1]),columns=[t('号码','Number'),t('遗漏','Gap')]))
elif p=='pairs':
    k=st.radio(t('组合大小','Combination size'),[2,3],horizontal=True); limit=st.select_slider(t('显示数量','Rows'),[20,50,100,500]); ct=Counter(c for row in arr.itertuples(index=False,name=None) for c in combinations(sorted(row),k)); table(pd.DataFrame([(' – '.join(f'{x:02d}' for x in c),v) for c,v in ct.most_common(limit)],columns=[t('组合','Combination'),t('次数','Count')]))
elif p=='trend':
    for label,series in [(t('奇数个数','Odd numbers'),arr.mod(2).sum(axis=1)),(t('大号个数','High numbers')+f' (> {n//2})',arr.gt(n//2).sum(axis=1)),(t('相邻连号对子数','Consecutive pairs'),arr.apply(lambda r:sum(b-a==1 for a,b in zip(sorted(r),sorted(r)[1:])),axis=1)),(t('和值','Sum'),arr.sum(axis=1))]:
        st.subheader(label); themed_bar(series.value_counts().sort_index())
elif p=='heat':
    h=f.head(200); rows=[{'Draw':f'{r.DrawDate:%Y-%m-%d} / {r.DrawNo}','Number':int(r[c]),'Present':1} for _,r in h.iterrows() for c in NUMS]; st.caption(t('最多显示最近200期','Up to 200 recent draws')); themed_chart(alt.Chart(pd.DataFrame(rows)).mark_rect(color='#60a5fa' if night else '#2563eb').encode(x=alt.X('Number:O',scale=alt.Scale(domain=list(range(1,n+1)))),y=alt.Y('Draw:O',sort=list(dict.fromkeys(r['Draw'] for r in rows))),tooltip=['Draw','Number']).properties(height=max(220,len(h)*9)))
elif p=='history':
    chosen=st.multiselect(t('自选号码','Choose numbers'),list(range(1,n+1)),max_selections=6); minimum=st.slider(t('最少匹配数','Minimum matches'),0,len(chosen),len(chosen)) if chosen else 0
    date=st.date_input(t('开奖日期（可选）','Draw date (optional)'),value=None)
    h=d.copy()
    if date: h=h[h.DrawDate.dt.date==date].copy()
    h['Matches']=h[NUMS].isin(chosen).sum(axis=1); h=h[h.Matches>=minimum]; h.DrawDate=h.DrawDate.dt.strftime('%Y-%m-%d'); table(h.head(500).fillna('N/A')); st.download_button('CSV',h.to_csv(index=False).encode('utf-8-sig'),'history.csv')
elif p=='back':
    st.subheader(t('历史频率回测','Historical frequency backtest')); st.caption(t('仅使用每期之前的数据，比较热门六号与均匀随机基准；不预测未来。','Uses only preceding draws; compares six most frequent numbers with uniform random baseline; not predictive.'))
    train=st.selectbox(t('训练期数','Training draws'),[30,50,100,200]); test=st.selectbox(t('测试期数','Test draws'),[30,100,200]);
    if st.button(t('运行回测','Run backtest')):
        hist=d.iloc[::-1][NUMS].to_numpy(); rng=random.Random(42); results=[]
        for i in range(max(train,len(hist)-test),len(hist)):
            c=Counter(hist[i-train:i].ravel()); top=sorted(range(1,n+1),key=lambda x:(-c[x],x))[:6]; actual=set(hist[i]); results.append({'Frequency':len(actual.intersection(top)),'Random':len(actual.intersection(rng.sample(range(1,n+1),6)))})
        r=pd.DataFrame(results); st.write(r.mean().rename(t('平均匹配数','Mean matches'))); themed_bar(pd.DataFrame({col:r[col].value_counts() for col in r}).reindex(range(7)).fillna(0)); st.caption(t('随机基准固定种子42；单次历史实验不代表未来优势。','Random baseline seed 42; one historical experiment does not imply future advantage.'))
if p=='home':
    st.subheader(t('号码工作室','Number Studio'))
    p=st.radio(t('选择功能','Choose a tool'),['smart','random','favorite'],format_func=lambda x: {'smart':t('智能号码','Smart Number'),'random':t('随机号码','Random Number'),'favorite':t('收藏号码','Favorite Number')}[x],horizontal=True,key='home_studio')
    st.session_state.setdefault('game_for_home',next(iter(GAMES)))
    st.session_state['_home_game']=st.session_state.game_for_home
    st.radio(t('选择游戏','Select Game'),list(GAMES),key='_home_game',horizontal=True,on_change=lambda: st.session_state.update(game_for_home=st.session_state['_home_game']))
    game=st.session_state.game_for_home; n=GAMES[game]
    d=load((ROOT/'data'/f'Toto6{n}.txt').read_bytes(),n)
if p in ('smart','random','favorite','tickets'):
    # Only in-memory per-session data; no global guest identity or database.
    st.session_state.setdefault('private_tickets',[])
    st.session_state.setdefault('next_ticket_id',1)
    identity='session'
    def save_ticket(nums,kind):
        rows=st.session_state.private_tickets
        if any(r[1:]==(n,kind,sorted(nums)) for r in rows):
            st.info(t('组合已保存','Already saved')); return True
        if len(rows)>=100:
            st.warning(t('每个会话最多100组','Maximum 100 saved combinations per session')); return False
        rows.append((st.session_state.next_ticket_id,n,kind,sorted(nums)))
        st.session_state.next_ticket_id+=1
        return True
    def inspect(nums,history,collapse_histogram=False):
        balls(nums,limit=history.attrs.get('limit',n)); a,b,c=st.columns(3); odd=sum(x%2 for x in nums); a.metric(t('奇偶','Odd / Even'),f'{odd} : {6-odd}'); b.metric(t('和值','Sum'),sum(nums)); c.metric(t('历史最高匹配','Max historical match'),int(history[NUMS].isin(nums).sum(axis=1).max()))
        histogram=history[NUMS].isin(nums).sum(axis=1).value_counts().reindex(range(7),fill_value=0)
        if collapse_histogram:
            with st.expander(t('查看统计图','View Statistics'), expanded=False):
                themed_bar(histogram)
        else:
            themed_bar(histogram)
    if p=='tickets':
        st.caption(t('仅当前会话保存，刷新或断开可能丢失。并非真实彩票。','Session-only saved combinations; refresh or disconnect may clear them. Not purchased tickets.'))
        saved=list(reversed(st.session_state.private_tickets))
        if not saved: st.info(t('暂无保存组合','No saved combinations yet'))
        page=st.selectbox(t('页码','Page'),range(1,max(1,(len(saved)+9)//10)+1))
        for tid,limit,kind,nums in saved[(page-1)*10:page*10]:
            with st.container(border=True):
                st.write(f'6/{limit} · {kind.title()}'); balls(nums,limit)
                if kind=='favorite':
                    edit=st.multiselect(t('修改号码','Edit numbers'),range(1,limit+1),default=nums,max_selections=6,key=f'edit{tid}')
                    if st.button(t('保存修改','Save changes'),key=f'editbtn{tid}',disabled=len(edit)!=6):
                        st.session_state.private_tickets=[(i,g,k,sorted(edit) if i==tid else v) for i,g,k,v in st.session_state.private_tickets]
                        st.rerun()
                with st.expander(t('历史匹配','Historical matches')): inspect(nums,load((ROOT/'data'/f'Toto6{limit}.txt').read_bytes(),limit))
                if st.button(t('删除','Delete'),key=f'del{tid}'):
                    st.session_state.private_tickets=[r for r in st.session_state.private_tickets if r[0]!=tid]
                    st.rerun()
    elif p=='favorite':
        st.subheader(t('收藏号码','Favorite Number')); pick=st.multiselect(t('选择喜欢的六个号码','Choose your six favorite numbers'),range(1,n+1),max_selections=6,key=f'fav{n}')
        if st.button(t('创建收藏号码组合','Create Favorite Number Ticket'),type='primary',disabled=len(pick)!=6): 
            if save_ticket(sorted(pick),'favorite'): st.success(t('已保存到我的组合','Saved to My Tickets'))
        if len(pick)==6: inspect(sorted(pick),d)
    else:
        st.subheader(t('智能号码','Smart Number') if p=='smart' else t('随机号码','Random Number'))
        st.caption(t('自动生成号码组合，并提供历史统计分析。','Automatically generate number combinations with historical statistical insights.') if p=='smart' else t('均匀随机抽样。','Uniform random sampling.'))
        k=st.selectbox(t('组合数量','Number of tickets'),[1,3,5,10,20]); key=f'generated_{identity}_{p}_{n}'
        if st.button(t('创建智能号码组合','Create Smart Number Tickets') if p=='smart' else t('创建随机号码组合','Create Random Number Tickets'),type='primary'):
            now=time.monotonic()
            if now-st.session_state.get('last_generate',-100)<2:
                st.warning(t('请稍后再试','Please retry in a moment')); st.stop()
            st.session_state.last_generate=now
            st.session_state[key]=[]
            while len(st.session_state[key])<k:
                candidate=sorted(random.SystemRandom().sample(range(1,n+1),6))
                if candidate not in st.session_state[key]: st.session_state[key].append(candidate)
            st.session_state['saved_'+key]=[]
        for i,nums in enumerate(st.session_state.get(key,[])):
            with st.container(border=True):
                if p=='smart': inspect(nums,d,collapse_histogram=True)
                else: balls(nums)
                if st.button(t('保存组合','Save ticket'),key=f'save_{key}_{i}',disabled=i in st.session_state.get('saved_'+key,[])):
                    if save_ticket(nums,p): st.session_state.setdefault('saved_'+key,[]).append(i); st.rerun()
        if st.session_state.get(key) and st.button(t('全部保存','Save All to My Tickets'),key='all_'+key):
            for i,nums in enumerate(st.session_state[key]):
                if i not in st.session_state.get('saved_'+key,[]):
                    if save_ticket(nums,p): st.session_state.setdefault('saved_'+key,[]).append(i)
            st.rerun()
elif p=='preferences':
    st.subheader(t('语言与外观','Language & Appearance'))
    st.session_state['_pref_language']=st.session_state.language
    st.session_state['_pref_appearance']=st.session_state.appearance
    st.radio('Language / 语言',['English','中文'],key='_pref_language',horizontal=True,on_change=persist_preference,args=('language',))
    st.radio(t('主题','Theme'),['Light','Dark'],key='_pref_appearance',horizontal=True,on_change=persist_preference,args=('appearance',))
    st.caption(t('设置仅保留在当前浏览器会话，刷新可能重置。','Preferences are session-only and may reset on refresh.'))
elif p=='member':
    st.subheader(t('会员与账户','Membership & Account'))
    st.info(t('会员中心独立测试中；登录状态暂不与主站共享。现有统计工具仍免费。','The member portal is a separate beta; its login session is not shared with this app. Existing statistics remain free.'))
    st.link_button(t('打开会员中心','Open My Account'), 'https://lottosmartai.github.io/member.html')
    st.caption(t('每日额度与积分仅显示数据库配置，未实施扣除；充值关闭。现有收藏仍仅存于会话。','Daily allowance and credits display database settings only; no deductions or top-ups. Existing saved combinations remain session-only.'))
if section=='home': st.markdown('<div class="drawcard" style="text-align:center;color:#64748b">'+t('广告预留位置（未接入）','ADVERTISEMENT SPACE (inactive)')+'</div>',unsafe_allow_html=True)
st.divider()
st.markdown('### LottoAnalyze')
st.caption('Malaysia’s Smart Lotto Analytics Platform · Public Beta')
st.markdown(t('客服：','Support: ')+'[lottosmartai@gmail.com](mailto:lottosmartai@gmail.com)')
with st.expander(t('关于 / 联系我们','About / Contact Us')):
    st.write(t('独立历史统计平台，非 Sports Toto 官方网站。联系邮箱如上。','Independent historical statistics platform, not affiliated with Sports Toto. Contact the support email above.'))
with st.expander(t('隐私政策（测试版）','Privacy notice (beta)')):
    st.write(t('独立会员测试中心使用 Google 登录，Supabase 新加坡数据库保存测试账户资料和积分记录。主站尚未共享登录状态，不开放付款。号码收藏和语言主题仅在会话内保存。托管服务可能处理 IP、浏览器和运行日志；邮件联系会向客服提供你的邮箱及邮件内容。请勿发送敏感资料。','The separate member beta uses Google sign-in and Supabase in Singapore to store test account and credit records. The main app does not share that login session. Payments are disabled. Saved combinations and preferences remain in the active session. Hosting providers may process IP addresses, browser details and operational logs. Email contact shares your address and message with support; do not send sensitive information.'))
with st.expander(t('使用条款 / 免责声明','Terms / Disclaimer')):
    st.write(t('仅供历史研究及信息参考。结果可能不完整或有误，请核对官方来源。Smart 与 Random 均为随机抽样，历史统计不能提高中奖概率。本站不接受下注或销售彩票。','For historical research and information only. Results may be incomplete or incorrect; verify with official sources. Smart and Random use random sampling; historical statistics do not improve winning odds. No wagering or lottery sales.'))
with st.expander(t('负责任博彩','Responsible Gaming')):
    st.write(t('仅供符合当地法定年龄的成年人使用。不要把彩票当作收入来源，不要追逐损失。如有困扰请寻求专业帮助。','For adults meeting local legal age requirements. Do not treat lotteries as income or chase losses. Seek professional support if gambling causes harm.'))
st.caption('© 2026 LottoAnalyze Malaysia · Public Beta')
