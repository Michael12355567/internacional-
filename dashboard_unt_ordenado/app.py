from pathlib import Path
from datetime import date
from html import escape
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title='UNT | Observatorio de Internacionalización',page_icon='🌐',layout='wide',initial_sidebar_state='expanded')
DATA=Path(__file__).resolve().parent/'data'
NAVY='#10233F'; BLUE='#2463B5'; TEAL='#008B83'; GOLD='#D9A441'; RED='#BC4A52'; GRAY='#8A99AD'
PAL=[BLUE,TEAL,GOLD,RED,'#785BB0',GRAY,'#4F91BC','#A96D40']
STATES=['Vigente','Por vencer (180 días)','Vencido','Inicio futuro','Fecha no determinada','Término no fechado','Fechas inconsistentes']
STATE_COL=dict(zip(STATES,[TEAL,GOLD,RED,BLUE,GRAY,'#785BB0','#A96D40']))
ISO={'ESPAÑA':'ESP','BRASIL':'BRA','MÉXICO':'MEX','CHILE':'CHL','ESTADOS UNIDOS':'USA','COLOMBIA':'COL','FRANCIA':'FRA','ARGENTINA':'ARG','RUSIA':'RUS','COSTA RICA':'CRI','REPÚBLICA CHECA':'CZE','ECUADOR':'ECU','ITALIA':'ITA','CUBA':'CUB','BOLIVIA':'BOL','URUGUAY':'URY','ALEMANIA':'DEU','AUSTRIA':'AUT','NIGERIA':'NGA','ISRAEL':'ISR','PARAGUAY':'PRY','PUERTO RICO':'PRI'}
CSS='''<style>
:root {--unt-ink:#142842;--unt-muted:#536780;--unt-line:#DFE7F0;--unt-paper:#FFFFFF;}
.stApp {background:#F3F6FA;color:var(--unt-ink);font-family:system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;}
.block-container {max-width:1510px;padding:3.5rem 2.5rem 3rem;}
[data-testid="stVerticalBlock"] {gap:1.15rem;}
[data-testid="stHorizontalBlock"] {gap:1.5rem;align-items:stretch;}
section[data-testid="stSidebar"] {background:#F8FAFD;border-right:1px solid #DFE7F0;}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap:1rem;}
section[data-testid="stSidebar"] [role="radiogroup"] {gap:.45rem;}
section[data-testid="stSidebar"] [role="radiogroup"] label {padding:12px 10px;border-radius:9px;line-height:1.4;}
section[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:#E7EEF7;}
.brand {background:#10233F;color:#fff;border-radius:14px;padding:22px 18px;font-size:1.15rem;font-weight:800;letter-spacing:.025em;line-height:1.4;border-bottom:3px solid #D9A441;}
.brand small {font-size:.70rem;color:#D1DDED;letter-spacing:.08em;display:block;margin-top:12px;line-height:1.6;font-weight:500;}
.sidefoot {font-size:.82rem;color:#536780;line-height:1.8;}
.hero {background:linear-gradient(110deg,#10233F,#224F79);color:#fff;padding:32px 36px;border-radius:18px;border-bottom:4px solid #D9A441;}
.hero .eyebrow {font-size:.75rem;letter-spacing:.11em;font-weight:650;color:#D6E3F4;line-height:1.6;}
.hero h1 {color:white;font-size:clamp(1.65rem,2.4vw,2.4rem);line-height:1.2;margin:13px 0 12px;padding:0;font-weight:760;letter-spacing:-.025em;}
.hero p {color:#E0EAF5;font-size:1rem;line-height:1.65;margin:0;max-width:850px;}
.kpi-wrap {container-type:inline-size;}
.kpi-grid {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px;align-items:stretch;width:100%;}
.kpi {box-sizing:border-box;background:white;border:1px solid var(--unt-line);border-radius:14px;padding:20px 20px 22px;min-height:190px;display:flex;flex-direction:column;box-shadow:0 3px 12px rgba(20,40,66,.045);border-top:3px solid var(--accent);overflow-wrap:anywhere;}
.kpi-head {display:flex;align-items:flex-start;gap:12px;min-height:48px;}
.kpi-label {font-size:.92rem;font-weight:650;color:#445B75;line-height:1.5;flex:1;}
.kpi-icon {flex:none;border-radius:9px;width:32px;height:32px;display:grid;place-items:center;background:#EDF3FA;color:var(--accent);font-size:1.05rem;font-weight:750;}
.kpi-value {font-size:2.35rem;font-weight:780;line-height:1.15;letter-spacing:-.035em;color:var(--unt-ink);margin:12px 0 14px;font-variant-numeric:tabular-nums;}
.kpi-note {font-size:.82rem;color:#536780;line-height:1.5;margin-top:auto;}
.section {font-size:1.23rem;font-weight:740;color:var(--unt-ink);margin:20px 0 2px;padding:0 0 12px;border-bottom:1px solid var(--unt-line);line-height:1.4;letter-spacing:-.015em;}
.chart-title {font-size:1.03rem;font-weight:700;line-height:1.5;color:var(--unt-ink);padding:2px 0 0;min-height:3.1rem;overflow-wrap:anywhere;}
.note {background:#FFFFFF;border:1px solid var(--unt-line);border-left:3px solid #2463B5;padding:17px 20px;border-radius:10px;font-size:.93rem;color:#344D6B;line-height:1.7;}
[data-testid="stVerticalBlockBorderWrapper"] {background:#fff;border-radius:14px;}
[data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] {min-width:0;}
div[data-testid="stPlotlyChart"] {width:100%;min-width:0;}
div[data-testid="stDataFrame"] {border:1px solid var(--unt-line);border-radius:10px;overflow:hidden;}
[data-testid="stWidgetLabel"] p {font-size:.89rem;font-weight:600;line-height:1.5;}
[data-testid="stCaptionContainer"] p {font-size:.84rem;line-height:1.65;color:#536780;}
.stDownloadButton button {border-color:#CAD7E6;color:#173B66;padding:9px 16px;}
@container (max-width:940px){.kpi-grid{grid-template-columns:repeat(2,minmax(0,1fr));}}
@container (max-width:430px){.kpi-grid{grid-template-columns:1fr;}}
@media(max-width:1250px){.block-container{padding-left:1.8rem;padding-right:1.8rem;}.kpi{min-height:170px;}}
@media(max-width:760px){.block-container{padding:3rem 1rem 2rem;}.hero{padding:24px 20px;}.kpi-grid{gap:12px;}.kpi{padding:15px;min-height:175px;}.kpi-value{font-size:1.95rem;}.kpi-head{gap:6px;}.kpi-icon{width:26px;height:26px;}.kpi-label{font-size:.84rem;}[data-testid="stHorizontalBlock"]{gap:1rem;}.section{font-size:1.1rem;}}
@media(max-width:430px){.kpi-grid{grid-template-columns:1fr;}.kpi{min-height:140px;}.kpi-head{min-height:32px;}}
</style>'''
st.markdown(CSS,unsafe_allow_html=True)

def clean(x): return x.fillna('No consignado').astype(str).str.strip().replace('', 'No consignado')
def parse_dates(s): return pd.to_datetime(s,errors='coerce',format='mixed').dt.normalize()
@st.cache_data(show_spinner=False)
def load():
    n=pd.read_csv(DATA/'convenios_nacionales.csv'); i=pd.read_csv(DATA/'convenios_internacionales.csv'); m=pd.read_csv(DATA/'movilidad_academica.csv')
    for d in (n,i,m):
        for c in d.select_dtypes(include='object'): d[c]=clean(d[c])
        d['Año']=pd.to_numeric(d['Año'],errors='coerce').astype('Int64')
    def tipo_nacional(x):
        t=x.lower()
        if 'marco' in t: return 'Marco'
        if 'espec' in t: return 'Específico'
        if 'docente' in t or 'asistencial' in t: return 'Docente-asistencial'
        if 'cultural' in t or 'lingü' in t: return 'Cultural / lingüístico'
        if 'administr' in t: return 'Administración'
        if 'cooper' in t: return 'Cooperación'
        return 'Otros'
    n['Tipo analítico']=n['Tipo'].map(tipo_nacional)
    i['País']=i['País'].replace({'Méxcio':'México'}); i['ISO']=i['País'].str.upper().map(ISO)
    for d in (n,i):
        d['Inicio']=parse_dates(d['Inicio original']); d['Fin']=parse_dates(d['Término original'])
    m['Participaciones']=pd.to_numeric(m['Participaciones'],errors='coerce').fillna(0)
    m['Territorio analítico']=m['Territorio'].replace({'DERECHO':'NO CLASIFICADO'}); m['ISO']=m['Territorio analítico'].map(ISO)
    m['Dirección']=m['Dirección'].replace({'EMIGRATORIA':'Saliente','IMIGRATORIA':'Entrante'})
    m['Universidad contraparte']=m['Universidad destino'].where(m['Dirección']=='Saliente',m['Universidad origen'])
    return n,i,m

def with_status(d,cut):
    d=d.copy(); cut=pd.Timestamp(cut); end=cut+pd.Timedelta(days=180)
    def classify(r):
        a,b=r['Inicio'],r['Fin']
        if pd.notna(a) and pd.notna(b) and b<a: return 'Fechas inconsistentes'
        if pd.notna(a) and a>cut: return 'Inicio futuro'
        if pd.notna(b) and b<cut: return 'Vencido'
        if pd.isna(a): return 'Fecha no determinada'
        if pd.isna(b): return 'Término no fechado' if r['Término original']!='No consignado' else 'Fecha no determinada'
        return 'Por vencer (180 días)' if b<=end else 'Vigente'
    d['Estado']=d.apply(classify,axis=1) if len(d) else pd.Series(index=d.index,dtype=str)
    return d

def fmt(v): return f'{int(v):,}'.replace(',',' ')
def percentage(a,b): return f'{100*a/b:.1f} %' if b else '—'
def count(d): return len(d)
def total(d): return d['Participaciones'].sum()
def active(d): return d['Estado'].isin(STATES[:2]).sum()
def soon(d): return (d['Estado']==STATES[1]).sum()
def kpi(label,value,note='',icon='↗',color=BLUE):
    return f'<div class="kpi" style="--accent:{color}"><div class="kpi-head"><div class="kpi-label">{escape(label)}</div><div class="kpi-icon">{escape(icon)}</div></div><div class="kpi-value">{escape(str(value))}</div><div class="kpi-note">{escape(note)}</div></div>'
def cards(items):
    st.markdown('<div class="kpi-wrap"><div class="kpi-grid">'+''.join(kpi(*args) for args in items)+'</div></div>',unsafe_allow_html=True)
def section(t): st.markdown(f'<div class="section">{escape(t)}</div>',unsafe_allow_html=True)
def note(t): st.markdown(f'<div class="note">{escape(t)}</div>',unsafe_allow_html=True)
def graph(fig,height=390):
    # Keep heading in a separate wrapping block, not inside the plot canvas.
    heading=fig.layout.title.text or 'Visualización estadística'
    pie=any(t.type=='pie' for t in fig.data)
    is_geo=any(t.type=='choropleth' for t in fig.data)
    show_legend=pie or (len(fig.data)>1 and any(t.showlegend is not False for t in fig.data))
    fig.update_layout(title=None,height=height,margin=dict(l=12,r=24,t=20,b=105 if pie else 72 if show_legend else 35),paper_bgcolor='white',plot_bgcolor='white',font=dict(family='Arial, sans-serif',size=12,color=NAVY),legend=dict(orientation='h',y=-.12,x=0,yanchor='top',xanchor='left',font=dict(size=11),tracegroupgap=8),hoverlabel=dict(bgcolor='white',font_color=NAVY),colorway=PAL,showlegend=show_legend)
    fig.update_xaxes(showgrid=False,automargin=True,tickfont=dict(size=11)); fig.update_yaxes(gridcolor='#E9EEF5',zeroline=False,automargin=True,tickfont=dict(size=11))
    if is_geo: fig.update_layout(margin=dict(l=0,r=0,t=12,b=12))
    with st.container(border=True):
        st.markdown(f'<div class="chart-title">{escape(heading)}</div>',unsafe_allow_html=True)
        st.plotly_chart(fig,use_container_width=True,config={'displaylogo':False,'displayModeBar':False,'responsive':True})
def empty(title):
    f=go.Figure(); f.add_annotation(text='Sin registros para esta selección',showarrow=False,x=.5,y=.5,xref='paper',yref='paper'); f.update_xaxes(visible=False);f.update_yaxes(visible=False);f.update_layout(title=title);graph(f,420)
def group(d,cols,weight=None):
    return (d.groupby(cols,dropna=False)[weight].sum().reset_index(name='Valor') if weight else d.groupby(cols,dropna=False).size().reset_index(name='Valor'))
def bars(d,col,title,weight=None,top=10):
    if d.empty: return empty(title)
    g=group(d,[col],weight).sort_values('Valor',ascending=False).head(top).sort_values('Valor'); g['Etiqueta']=g[col].astype(str).map(lambda v:v if len(v)<=29 else v[:26]+'…')
    f=px.bar(g,x='Valor',y='Etiqueta',orientation='h',text='Valor',title=title,custom_data=[col],color_discrete_sequence=[BLUE]);f.update_traces(textposition='outside',cliponaxis=False,hovertemplate='%{customdata[0]}: %{x}<extra></extra>');f.update_layout(xaxis_title=None,yaxis_title=None);f.update_xaxes(range=[0,max(g.Valor.max()*1.24,1)]);graph(f,420)
def annual(d,title,weight=None,split=None):
    if d.empty: return empty(title)
    g=group(d,['Año']+([split] if split else []),weight);g['Año']=g['Año'].astype(str)
    f=px.bar(g,x='Año',y='Valor',color=split,barmode='group',text='Valor' if len(g)<=10 else None,title=title,color_discrete_sequence=PAL);f.update_traces(textposition='outside',cliponaxis=False);f.update_layout(xaxis_title=None,yaxis_title=None);f.update_xaxes(type='category',tickangle=-45 if g['Año'].nunique()>8 else 0);f.update_yaxes(range=[0,max(g.Valor.max()*1.25,1)]);graph(f,420)
def donut(d,col,title,weight=None):
    if d.empty: return empty(title)
    g=group(d,[col],weight);f=px.pie(g,names=col,values='Valor',hole=.68,title=title,color=col,color_discrete_map=STATE_COL if col=='Estado' else None,color_discrete_sequence=PAL);f.update_traces(textinfo='percent',textposition='inside',insidetextorientation='horizontal');f.update_layout(uniformtext_minsize=11,uniformtext_mode='hide');f.add_annotation(text=fmt(g.Valor.sum()),x=.5,y=.5,showarrow=False,font=dict(size=25,color=NAVY));graph(f,420)
def world(d,territory,weight=None):
    valid=d[d['ISO'].notna()]; title='Presencia internacional · mapa mundial'
    if valid.empty: return empty(title)
    g=group(valid,['ISO',territory],weight); f=px.choropleth(g,locations='ISO',color='Valor',hover_name=territory,color_continuous_scale=['#E4EFFA','#2463B5','#10233F'],title=title,labels={'Valor':'Registros' if weight is None else 'Participaciones'});f.update_geos(projection_type='natural earth',showframe=False,showcoastlines=True,coastlinecolor='#C8D5E2',showland=True,landcolor='#EDF1F5',showocean=True,oceancolor='#F8FAFC',bgcolor='white');graph(f,420)
    if len(valid)!=len(d): st.caption(f'Fuera del mapa por territorio no identificable: {fmt(total(d[d.ISO.isna()]) if weight else len(d[d.ISO.isna()]))}. Incluidos en el total.')
def select(d,col,label,key):
    vals=sorted(d[col].dropna().unique().tolist()); selected=st.multiselect(label,vals,key=key,placeholder='Todos');return d[d[col].isin(selected)] if selected else d

def search(d,col,key):
    q=st.text_input('Buscar '+col.lower(),key=key,placeholder='Escriba una palabra…').strip();return d[d[col].str.contains(q,case=False,regex=False,na=False)] if q else d

def table(d,columns,name):
    v=d[columns].copy();st.dataframe(v,use_container_width=True,hide_index=True,height=min(430,40+35*max(1,len(v))));st.download_button('Descargar selección CSV',v.to_csv(index=False).encode('utf-8-sig'),file_name=name+'.csv',mime='text/csv',key=name)

try: nat,intl,mov=load()
except Exception as e: st.error('No se pudieron cargar las bases. Comprueba la carpeta data/.');st.exception(e);st.stop()
PAGES=['Resumen ejecutivo','Convenios nacionales','Convenios internacionales','Movilidad académica','Calidad y ficha técnica']
with st.sidebar:
    st.markdown('<div class="brand">UNT <span style="color:#D9A441">/</span> ESTADÍSTICA<small>OBSERVATORIO INSTITUCIONAL</small></div>',unsafe_allow_html=True)
    st.divider(); page=st.radio('Navegación',PAGES,label_visibility='collapsed');st.divider()
    years=sorted(set(nat.Año.dropna().astype(int))|set(intl.Año.dropna().astype(int))|set(mov.Año.dropna().astype(int)),reverse=True)
    year=st.selectbox('Año de registro / movilidad',['Todos los años']+years,index=0)
    cut=st.date_input('Fecha de corte de vigencia',value=date.today(),key='cut');st.caption('El corte se aplica a las fechas de convenios, no al año de registro.');st.divider();st.markdown('<div class="sidefoot">FUENTES · 3 bases institucionales<br>Unidad de Estadística<br>Universidad Nacional de Trujillo</div>',unsafe_allow_html=True)
nat=with_status(nat,cut);intl=with_status(intl,cut)
def fy(d): return d if year=='Todos los años' else d[d.Año==year]
n,i,m=fy(nat),fy(intl),fy(mov)
SUB=['Panorama de cooperación, cobertura internacional y movilidad académica.','Seguimiento por institución, tipo de convenio y estado a la fecha de corte.','Presencia territorial, cooperación formal y agenda de vencimientos.','Participaciones de estudiantes y docentes · flujos nacionales e internacionales.','Transparencia de fuentes, consistencia de registros y definiciones metodológicas.']
st.markdown(f'<div class="hero"><div class="eyebrow">UNIVERSIDAD NACIONAL DE TRUJILLO · INTELIGENCIA ESTADÍSTICA</div><h1>{escape(page)}</h1><p>{SUB[PAGES.index(page)]}</p></div>',unsafe_allow_html=True)
st.caption(f'Vista: {year}  ·  Corte de vigencia: {cut:%d/%m/%Y}  ·  Los conteos se refieren a registros, no necesariamente a personas únicas.')
if page==PAGES[0]:
    section('01 / Cooperación institucional')
    cards([('Convenios nacionales',fmt(len(n)),f'{fmt(active(n))} con vigencia acreditable','N',BLUE),('Convenios internacionales',fmt(len(i)),f'{fmt(active(i))} con vigencia acreditable','I',TEAL),('Países / territorios',fmt(i.País.nunique()),'Según convenios de la selección','◎',BLUE),('Alertas de vencimiento',fmt(soon(n)+soon(i)),f'Nacionales {soon(n)} · internacionales {soon(i)}','!',GOLD)])
    section('02 / Movilidad académica')
    cards([('Participaciones',fmt(total(m)),'Suma del campo TOTAL','Σ',BLUE),('Saliente',fmt(total(m[m.Dirección=='Saliente'])),percentage(total(m[m.Dirección=='Saliente']),total(m))+' de la selección','↗',TEAL),('Entrante',fmt(total(m[m.Dirección=='Entrante'])),percentage(total(m[m.Dirección=='Entrante']),total(m))+' de la selección','↙',BLUE),('Internacional',fmt(total(m[m.Modalidad=='INTERNACIONAL'])),percentage(total(m[m.Modalidad=='INTERNACIONAL']),total(m))+' de la selección','◎',GOLD)])
    section('03 / Evolución anual · histórico completo')
    annual(pd.concat([nat.assign(Ámbito='Nacional'),intl.assign(Ámbito='Internacional')]),'Convenios registrados por año',split='Ámbito')
    annual(mov,'Movilidad por año y dirección','Participaciones','Dirección')
    section('04 / Alcance geográfico de convenios')
    a,b=st.columns([1.25,1],gap="large")
    with a: world(i,'País')
    with b: bars(i,'País','Principales países / territorios',top=8)
    if not i.empty:
        lead=i.País.value_counts();note(f'{lead.index[0]} concentra {fmt(lead.iloc[0])} convenios de la selección. Los registros históricos no equivalen al número de convenios vigentes.')
    note('La evolución anual utiliza el histórico completo para ofrecer contexto incluso al seleccionar un año. Las demás visualizaciones respetan el año seleccionado.')
elif page in PAGES[1:3]:
    international=page==PAGES[2]; d=(i if international else n).copy(); full=intl if international else nat
    with st.expander('Filtros de consulta',expanded=True):
        a,b,c=st.columns(3,gap="medium")
        with a: d=select(d,'Tipo' if international else 'Tipo analítico','Tipo de convenio','ct')
        with b: d=select(d,'Estado','Estado de vigencia','ce')
        with c: d=select(d,'País' if international else 'Institución','País / territorio' if international else 'Institución','ci')
        d=search(d,'Institución','cs')
    section('Indicadores de la selección')
    cards([('Convenios registrados',fmt(len(d)),'Registros filtrados','Σ',BLUE),('Vigencia acreditable',fmt(active(d)),percentage(active(d),len(d))+' de la selección','✓',TEAL),('Por vencer',fmt(soon(d)),'Incluidos en vigencia acreditable','!',GOLD),('Países / territorios' if international else 'Instituciones',fmt(d['País' if international else 'Institución'].nunique()),'Valores distintos','◎',BLUE)])
    section('Composición y vigencia')
    a,b=st.columns(2,gap="large")
    with a: donut(d,'Estado','Estado de vigencia a la fecha de corte')
    with b: donut(d,'Tipo' if international else 'Tipo analítico','Composición por tipo de convenio')
    section('Distribución de convenios')
    if international:
        a,b=st.columns([1.2,1],gap="large");
        with a: world(d,'País')
        with b: bars(d,'País','Países / territorios con más convenios')
    else:
        a,b=st.columns(2,gap="large")
        with a: bars(d,'Institución','Instituciones con más convenios')
        with b: annual(d,'Registros anuales de la selección')
    section('Agenda de vencimientos')
    cols=['Institución']+(['País'] if international else [])+['Tipo','Inicio original','Término original','Estado','Resolución','Año']
    alert=d[d.Estado==STATES[1]].sort_values('Fin');st.caption('Convenios activos que vencen dentro de los próximos 180 días.');table(alert,cols,'agenda_'+('int' if international else 'nac'))
    section('Detalle de convenios');table(d.sort_values(['Año','Institución'],ascending=[False,True]),cols,'convenios_'+('int' if international else 'nac'))
    note('La vigencia acreditable requiere fechas de inicio y término interpretables. Las cláusulas de término abierto, fechas faltantes e inconsistencias se muestran por separado; no se presumen vigentes.')
elif page==PAGES[3]:
    d=m.copy()
    with st.expander('Filtros de movilidad',expanded=False):
        a,b,c=st.columns(3,gap="medium")
        with a: d=select(d,'Modalidad','Modalidad','mm')
        with b: d=select(d,'Dirección','Dirección','md')
        with c: d=select(d,'Participante','Participante','mp')
        a,b,c=st.columns(3,gap="medium")
        with a: d=select(d,'Periodo','Periodo','me')
        with b: d=select(d,'Carrera','Carrera profesional','mc')
        with c: d=select(d,'Territorio analítico','Territorio','mt')
        d=select(d,'Género','Género','mg')
    section('Indicadores de movilidad')
    cards([('Participaciones',fmt(total(d)),'No son personas únicas','Σ',BLUE),('Saliente',fmt(total(d[d.Dirección=='Saliente'])),percentage(total(d[d.Dirección=='Saliente']),total(d)),'↗',TEAL),('Entrante',fmt(total(d[d.Dirección=='Entrante'])),percentage(total(d[d.Dirección=='Entrante']),total(d)),'↙',BLUE),('Internacional',fmt(total(d[d.Modalidad=='INTERNACIONAL'])),percentage(total(d[d.Modalidad=='INTERNACIONAL']),total(d)),'◎',GOLD)])
    section('Evolución y modalidad')
    a,b=st.columns([1.2,1],gap="large")
    with a: annual(d,'Participaciones por año y dirección','Participaciones','Dirección')
    with b: donut(d,'Modalidad','Modalidad de movilidad','Participaciones')
    section('Flujos y alcance territorial');a,b=st.columns([1,1.2],gap="large")
    with a:
        if d.empty: empty('Flujos por dirección y modalidad')
        else:
            g=group(d,['Dirección','Modalidad'],'Participaciones');labels=list(g.Dirección.unique())+list(g.Modalidad.unique());f=go.Figure(go.Sankey(node=dict(label=labels,pad=23,thickness=22,color=[BLUE if x=='Saliente' else TEAL if x=='Entrante' else GRAY for x in labels]),link=dict(source=[labels.index(x) for x in g.Dirección],target=[labels.index(x) for x in g.Modalidad],value=g.Valor.tolist())));f.update_layout(title='Flujos por dirección y modalidad');graph(f,420)
    with b: world(d[d.Modalidad=='INTERNACIONAL'],'Territorio analítico','Participaciones')
    section('Carreras y universidades vinculadas')
    a,b=st.columns(2,gap="large")
    with a: bars(d,'Carrera','Carreras con mayor movilidad','Participaciones')
    with b: bars(d,'Universidad contraparte','Universidades contraparte','Participaciones')
    section('Distribución territorial')
    a,b=st.columns(2,gap="large")
    with a: bars(d[d.Modalidad=='NACIONAL'],'Territorio analítico','Movilidad nacional por región','Participaciones')
    with b: bars(d[d.Modalidad=='INTERNACIONAL'],'Territorio analítico','Movilidad internacional por territorio','Participaciones')
    section('Detalle de movilidad agrupado');cols=['Año','Periodo','Modalidad','Dirección','Participante','Territorio analítico','Carrera','Universidad contraparte','Género']; detail=group(d,cols,'Participaciones').rename(columns={'Valor':'Participaciones'});table(detail,cols+['Participaciones'],'movilidad')
else:
    section('Inventario y control de calidad · histórico completo')
    q=pd.DataFrame([['Convenios nacionales',len(nat),int(nat.Inicio.isna().sum()),int(nat.Fin.isna().sum())],['Convenios internacionales',len(intl),int(intl.Inicio.isna().sum()),int(intl.Fin.isna().sum())],['Movilidad académica',len(mov),None,None]],columns=['Fuente','Registros','Inicio no interpretable','Término no interpretable']);st.dataframe(q,hide_index=True,use_container_width=True)
    note(f'Se normaliza «Méxcio» a «México» solo en el análisis. Hay {fmt(total(mov[mov.Territorio=="DERECHO"]))} participaciones con territorio «DERECHO»; se clasifican como NO CLASIFICADO y quedan fuera del mapa sin excluirse del total. Se preservan filas repetidas: no hay identificador individual para deduplicar.')
    section('Definiciones y criterios');st.markdown('''- **Convenios registrados:** conteo de filas de la fuente, por año de registro. No se combinan los registros nacionales e internacionales como indicador de internacionalización.
- **Vigencia acreditable:** inicio igual o anterior al corte y término igual o posterior, con fechas válidas y coherentes. Incluye los convenios por vencer en 180 días.
- **Participaciones:** suma del campo TOTAL de movilidad. No implica estudiantes o docentes únicos.
- **Cobertura geográfica:** países y territorios distintos registrados; los mapas excluyen territorios sin código geográfico válido.
- **Comparabilidad:** no se dispone de matrícula ni de metas oficiales; no se calcula una tasa de movilidad ni porcentaje de cumplimiento. El año de registro no equivale al año de vigencia. No se presupone que 2026 sea un año cerrado.
- **Tipo nacional:** agrupación analítica de las variantes de redacción; se conserva el tipo original en el detalle.
- **Publicación:** se usan copias de datos con campos necesarios para el análisis. No se incluyen coordinadores responsables ni objetivos narrativos de los convenios nacionales. Se recomienda autorización institucional antes de la publicación pública.''')
    section('Fuentes');st.markdown('CONVENIOS_NACIONALES_.xlsx · CONVENIOS_INTERNACIONALES.xlsx (Convenios) · MOVILIDAD_ACADEMICA.xlsx (Movilidad).')
st.divider();st.caption('UNT · Unidad de Estadística | Tablero de consulta y seguimiento institucional · Cifras según archivos proporcionados.')
