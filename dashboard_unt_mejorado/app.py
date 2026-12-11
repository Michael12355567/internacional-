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
.stApp{background:#F2F5FA;color:#182A43} .block-container{padding-top:2.8rem;max-width:1550px;padding-bottom:3rem}
section[data-testid="stSidebar"]{background:#10233F} section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"]{color:#E5EDF8} section[data-testid="stSidebar"] label,section[data-testid="stSidebar"] label p{color:#E5EDF8!important} section[data-testid="stSidebar"] [role="radiogroup"] label{padding:8px 4px;border-radius:8px} section[data-testid="stSidebar"] [role="radiogroup"] label:hover{background:#253D5F}
.brand{font-size:1.65rem;font-weight:850;letter-spacing:.04em;color:#FFF}.brand small{font-size:.68rem;color:#A9BCD7;letter-spacing:.12em;display:block;margin-top:5px}.sidefoot{font-size:.77rem;color:#A9BCD7;line-height:1.6}
.hero{background:linear-gradient(115deg,#10233F 0%,#183B67 70%,#176F81 100%);color:white;padding:27px 32px;border-radius:17px;position:relative;overflow:hidden;margin-bottom:13px;border-bottom:4px solid #D9A441}.hero:after{content:'UNT';position:absolute;right:25px;bottom:-24px;font-size:108px;font-weight:900;color:#ffffff0b;pointer-events:none}.hero .eyebrow{font-size:.68rem;letter-spacing:.16em;font-weight:750;color:#D8E5F7}.hero h1{color:white;font-size:2.05rem;line-height:1.15;margin:8px 0;padding:0;font-weight:800}.hero p{color:#DCE8F5;font-size:.94rem;margin:0;max-width:85%}.eyebrow2{color:#56708F;font-size:.73rem;font-weight:800;letter-spacing:.1em;text-transform:uppercase;margin-top:10px}.kpi{background:white;border:1px solid #E1E7EF;border-radius:13px;min-height:140px;padding:15px 17px;box-shadow:0 3px 14px #10233f08;border-top:3px solid var(--accent)}.kpi-head{display:flex;align-items:center;justify-content:space-between;gap:8px}.kpi-label{font-size:.79rem;font-weight:700;color:#546880;line-height:1.2}.kpi-icon{border-radius:8px;padding:5px 8px;background:#EEF3F9;color:var(--accent);font-size:.95rem;font-weight:800}.kpi-value{font-size:2.05rem;font-weight:850;line-height:1.2;letter-spacing:-.04em;color:#142842;margin:8px 0 5px}.kpi-note{font-size:.74rem;color:#63758B;line-height:1.3}.section{font-size:1.07rem;font-weight:800;color:#183451;margin:14px 0 3px}.note{background:#EAF1F9;border-left:3px solid #2463B5;padding:11px 14px;border-radius:7px;font-size:.84rem;color:#2C4563;margin:5px 0 12px;line-height:1.45}div[data-testid="stPlotlyChart"]{background:#fff;border:1px solid #E1E7EF;border-radius:13px;padding:6px;box-shadow:0 3px 14px #10233f06} div[data-testid="stDataFrame"]{border:1px solid #E1E7EF;border-radius:10px;overflow:hidden} div[data-testid="stMetric"]{background:white;border-radius:10px;padding:12px} .stDownloadButton button{border-color:#CAD7E6;color:#173B66} 
@media(max-width:700px){.hero{padding:20px}.hero h1{font-size:1.55rem}.kpi{min-height:120px}.block-container{padding-left:1rem;padding-right:1rem}}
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
    st.markdown(f'<div class="kpi" style="--accent:{color}"><div class="kpi-head"><div class="kpi-label">{escape(label)}</div><div class="kpi-icon">{escape(icon)}</div></div><div class="kpi-value">{escape(str(value))}</div><div class="kpi-note">{escape(note)}</div></div>',unsafe_allow_html=True)
def cards(items):
    for c,args in zip(st.columns(len(items)),items):
        with c: kpi(*args)
def section(t): st.markdown(f'<div class="section">{escape(t)}</div>',unsafe_allow_html=True)
def note(t): st.markdown(f'<div class="note">{escape(t)}</div>',unsafe_allow_html=True)
def graph(fig,height=330):
    fig.update_layout(height=height,margin=dict(l=15,r=20,t=55,b=35),paper_bgcolor='white',plot_bgcolor='white',font=dict(family='Arial',size=12,color=NAVY),title_font=dict(size=15,color=NAVY),legend=dict(orientation='h',y=-.18,x=0),hoverlabel=dict(bgcolor='white',font_color=NAVY),colorway=PAL)
    fig.update_xaxes(showgrid=False,automargin=True); fig.update_yaxes(gridcolor='#E9EEF5',zeroline=False,automargin=True)
    st.plotly_chart(fig,use_container_width=True,config={'displaylogo':False,'responsive':True})
def empty(title):
    f=go.Figure(); f.add_annotation(text='Sin registros para esta selección',showarrow=False,x=.5,y=.5,xref='paper',yref='paper'); f.update_xaxes(visible=False);f.update_yaxes(visible=False);f.update_layout(title=title);graph(f)
def group(d,cols,weight=None):
    return (d.groupby(cols,dropna=False)[weight].sum().reset_index(name='Valor') if weight else d.groupby(cols,dropna=False).size().reset_index(name='Valor'))
def bars(d,col,title,weight=None,top=10):
    if d.empty: return empty(title)
    g=group(d,[col],weight).sort_values('Valor',ascending=False).head(top).sort_values('Valor'); g['Etiqueta']=g[col].astype(str).map(lambda v:v if len(v)<=47 else v[:44]+'…')
    f=px.bar(g,x='Valor',y='Etiqueta',orientation='h',text='Valor',title=title,custom_data=[col],color_discrete_sequence=[BLUE]);f.update_traces(textposition='outside',cliponaxis=False,hovertemplate='%{customdata[0]}: %{x}<extra></extra>');f.update_layout(xaxis_title=None,yaxis_title=None);f.update_xaxes(range=[0,max(g.Valor.max()*1.24,1)]);graph(f,max(315,55+len(g)*31))
def annual(d,title,weight=None,split=None):
    if d.empty: return empty(title)
    g=group(d,['Año']+([split] if split else []),weight);g['Año']=g['Año'].astype(str)
    f=px.bar(g,x='Año',y='Valor',color=split,barmode='group',text='Valor',title=title,color_discrete_sequence=PAL);f.update_traces(textposition='outside',cliponaxis=False);f.update_layout(xaxis_title=None,yaxis_title=None);f.update_yaxes(range=[0,max(g.Valor.max()*1.25,1)]);graph(f,350)
def donut(d,col,title,weight=None):
    if d.empty: return empty(title)
    g=group(d,[col],weight);f=px.pie(g,names=col,values='Valor',hole=.68,title=title,color=col,color_discrete_map=STATE_COL if col=='Estado' else None,color_discrete_sequence=PAL);f.update_traces(textinfo='percent',textposition='inside');f.add_annotation(text=fmt(g.Valor.sum()),x=.5,y=.5,showarrow=False,font=dict(size=25,color=NAVY));graph(f,350)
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
    a,b=st.columns(2)
    with a: annual(pd.concat([nat.assign(Ámbito='Nacional'),intl.assign(Ámbito='Internacional')]),'Convenios registrados por año',split='Ámbito')
    with b: annual(mov,'Movilidad por año y dirección','Participaciones','Dirección')
    section('04 / Alcance geográfico de convenios')
    a,b=st.columns([1.5,1])
    with a: world(i,'País')
    with b: bars(i,'País','Principales países / territorios',top=8)
    if not i.empty:
        lead=i.País.value_counts();note(f'{lead.index[0]} concentra {fmt(lead.iloc[0])} convenios de la selección. Los registros históricos no equivalen al número de convenios vigentes.')
    note('La evolución anual utiliza el histórico completo para ofrecer contexto incluso al seleccionar un año. Las demás visualizaciones respetan el año seleccionado.')
elif page in PAGES[1:3]:
    international=page==PAGES[2]; d=(i if international else n).copy(); full=intl if international else nat
    a,b,c=st.columns(3)
    with a: d=select(d,'Tipo' if international else 'Tipo analítico','Tipo de convenio','ct')
    with b: d=select(d,'Estado','Estado de vigencia','ce')
    with c: d=select(d,'País' if international else 'Institución','País / territorio' if international else 'Institución','ci')
    d=search(d,'Institución','cs')
    cards([('Convenios registrados',fmt(len(d)),'Registros filtrados','Σ',BLUE),('Vigencia acreditable',fmt(active(d)),percentage(active(d),len(d))+' de la selección','✓',TEAL),('Por vencer',fmt(soon(d)),'Incluidos en vigencia acreditable','!',GOLD),('Países / territorios' if international else 'Instituciones',fmt(d['País' if international else 'Institución'].nunique()),'Valores distintos','◎',BLUE)])
    a,b=st.columns(2)
    with a: donut(d,'Estado','Estado de vigencia a la fecha de corte')
    with b: donut(d,'Tipo' if international else 'Tipo analítico','Composición por tipo de convenio')
    if international:
        a,b=st.columns([1.4,1]);
        with a: world(d,'País')
        with b: bars(d,'País','Países / territorios con más convenios')
    else:
        a,b=st.columns(2)
        with a: bars(d,'Institución','Instituciones con más convenios')
        with b: annual(d,'Registros anuales de la selección')
    section('Agenda de vencimientos')
    cols=['Institución']+(['País'] if international else [])+['Tipo','Inicio original','Término original','Estado','Resolución','Año']
    alert=d[d.Estado==STATES[1]].sort_values('Fin');st.caption('Convenios activos que vencen dentro de los próximos 180 días.');table(alert,cols,'agenda_'+('int' if international else 'nac'))
    section('Detalle de convenios');table(d.sort_values(['Año','Institución'],ascending=[False,True]),cols,'convenios_'+('int' if international else 'nac'))
    note('La vigencia acreditable requiere fechas de inicio y término interpretables. Las cláusulas de término abierto, fechas faltantes e inconsistencias se muestran por separado; no se presumen vigentes.')
elif page==PAGES[3]:
    d=m.copy();a,b,c,e=st.columns(4)
    with a: d=select(d,'Modalidad','Modalidad','mm')
    with b: d=select(d,'Dirección','Dirección','md')
    with c: d=select(d,'Participante','Participante','mp')
    with e: d=select(d,'Periodo','Periodo','me')
    a,b,c=st.columns(3)
    with a: d=select(d,'Carrera','Carrera profesional','mc')
    with b: d=select(d,'Territorio analítico','Territorio','mt')
    with c: d=select(d,'Género','Género','mg')
    cards([('Participaciones',fmt(total(d)),'No son personas únicas','Σ',BLUE),('Saliente',fmt(total(d[d.Dirección=='Saliente'])),percentage(total(d[d.Dirección=='Saliente']),total(d)),'↗',TEAL),('Entrante',fmt(total(d[d.Dirección=='Entrante'])),percentage(total(d[d.Dirección=='Entrante']),total(d)),'↙',BLUE),('Internacional',fmt(total(d[d.Modalidad=='INTERNACIONAL'])),percentage(total(d[d.Modalidad=='INTERNACIONAL']),total(d)),'◎',GOLD)])
    a,b=st.columns([1.4,1])
    with a: annual(d,'Participaciones por año y dirección','Participaciones','Dirección')
    with b: donut(d,'Modalidad','Modalidad de movilidad','Participaciones')
    section('Flujos y alcance territorial');a,b=st.columns([1,1.2])
    with a:
        if d.empty: empty('Flujos por dirección y modalidad')
        else:
            g=group(d,['Dirección','Modalidad'],'Participaciones');labels=list(g.Dirección.unique())+list(g.Modalidad.unique());f=go.Figure(go.Sankey(node=dict(label=labels,pad=23,thickness=22,color=[BLUE if x=='Saliente' else TEAL if x=='Entrante' else GRAY for x in labels]),link=dict(source=[labels.index(x) for x in g.Dirección],target=[labels.index(x) for x in g.Modalidad],value=g.Valor.tolist())));f.update_layout(title='Flujos por dirección y modalidad');graph(f,340)
    with b: world(d[d.Modalidad=='INTERNACIONAL'],'Territorio analítico','Participaciones')
    a,b=st.columns(2)
    with a: bars(d,'Carrera','Carreras con mayor movilidad','Participaciones')
    with b: bars(d,'Universidad contraparte','Universidades contraparte','Participaciones')
    a,b=st.columns(2)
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
