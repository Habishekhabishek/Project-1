from datetime import date, datetime
from pathlib import Path
from textwrap import dedent
import base64
import re
import io
import html
import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import text
from app.database import engine, SessionLocal, init_db, DB_PATH
from app.auth import hash_password, verify_password
from app.theme_bti import apply_bti_theme
from app.models_v2 import (
    AppUser, DesignationMaster, MachineMaster, ConsumableMaster, SizeMaster,
    DailyReportHeader, DispatchBalanceBatch, DispatchSettlementLog,
    DailyMachineEntry, DailyWorkerEntry, DailyConsumableEntry,
    DailyStockDispatchEntry,
)

st.set_page_config(page_title="BRIGHT TECH | Industrial ERP V2", page_icon="🏭", layout="wide", initial_sidebar_state="expanded")
st.session_state.ui_theme = "Light Gradient"
apply_bti_theme("Light Gradient")
LOGO = "https://brighttech.net.in/wp-content/uploads/2023/06/New-Project-3.webp"
DEFAULT_PROCESSES = ["P+R", "P+G", "D+R", "D+G", "D+S"]
DEFAULT_CUSTOMERS = ["ARJAS", "JSW", "MMF", "VENKADACHALAM", "DIRECT SALE"]

st.markdown('''<style>
#MainMenu, footer, [data-testid="stDeployButton"] {display:none!important}
.block-container {max-width:1460px!important;padding:1rem 1.25rem 2rem!important}
section[data-testid="stSidebar"] {background:linear-gradient(180deg,#091526,#132c4b)!important}
section[data-testid="stSidebar"] * {color:#e8f0fb!important}
section[data-testid="stSidebar"] [role="radiogroup"] label {border-radius:10px;padding:7px 9px}
section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background:#254d7d}
.stApp {background:linear-gradient(135deg,#f4f7fc,#eaf0f8)!important}
.bt-header {display:flex;justify-content:space-between;align-items:center;background:linear-gradient(110deg,#0b1930,#1e4b80);color:white;padding:17px 22px;border-radius:17px;margin-bottom:18px;box-shadow:0 14px 28px #0b19301a}
.bt-header strong {font-size:1.1rem;letter-spacing:.04em}.bt-header small {color:#c7d9ee}
.bt-kpi {border:1px solid #dbe5f0;border-radius:16px;background:white;padding:17px 18px;min-height:110px;box-shadow:0 8px 25px #0b19300c;transition:transform .18s ease,border-color .18s}
.bt-kpi:hover {transform:translateY(-3px);border-color:#93b7de}
.bt-kpi-label {color:#63758b;font-size:.69rem;font-weight:800;letter-spacing:.08em}
.bt-kpi-value {color:#0b1930;font-size:1.55rem;font-weight:850;margin-top:8px}
.bt-kpi-note {color:#6e7f93;font-size:.72rem;margin-top:5px}
.bt-section {font-size:1.13rem;font-weight:850;color:#142d4c;margin:17px 0 10px;border-left:4px solid #2b70b7;padding-left:11px}
.bt-pill {display:inline-block;padding:5px 12px;border-radius:100px;background:#dceefc;color:#1c5a92;font-size:.75rem;font-weight:800}
[data-testid="stVerticalBlockBorderWrapper"] {border-radius:16px!important}
[data-testid="stMetric"] {border:1px solid #dce6f1;background:white;border-radius:13px;padding:12px}
[data-testid="stDataFrame"] {border-radius:12px;overflow:hidden}
.stButton button[kind="primary"],.stDownloadButton button[kind="primary"] {border-radius:10px;background:linear-gradient(105deg,#1a4176,#2875b8);border:0;font-weight:750}
.stTextInput input,.stNumberInput input {border-radius:9px}
.st-key-bti_login_shell {max-width:980px;margin:5vh auto 0;background:white;border-radius:25px;padding:18px;box-shadow:0 25px 65px #0a203c2b;border:1px solid #e2e8f0}
.st-key-bti_login_form {padding:34px 24px}
.bt-login-overline {font-size:.72rem;letter-spacing:.15em;font-weight:850;color:#3670a5}
.bt-login-title {font-size:2.25rem;font-weight:900;color:#0c2543;line-height:1.12;margin:16px 0}
.bt-login-sub {color:#6b7f94;font-size:.9rem;line-height:1.65;margin-bottom:23px}
.bt-login-foot {border-top:1px solid #e2e8f0;padding-top:18px;margin-top:25px;text-align:center;color:#738499;font-size:.77rem}
.st-key-bti_login_form input {min-height:45px}
.st-key-bti_login_form button {min-height:47px}
.bt-steel {height:465px;border-radius:19px;position:relative;overflow:hidden;color:white;background:linear-gradient(130deg,#0a1628,#28486b)}
.bt-steel-photo {position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center}
.bt-steel::after {content:"";position:absolute;inset:0;background:linear-gradient(180deg,#06132622 0%,transparent 45%,#061326ed 100%)}
.bt-steel-logo {position:absolute;z-index:2;top:20px;left:20px;background:white;padding:9px 12px;border-radius:10px}
.bt-steel-logo img {height:34px;max-width:170px;object-fit:contain}
.bt-steel-copy {position:absolute;z-index:2;bottom:24px;left:24px;right:18px}
.bt-steel-copy strong {font-size:1.3rem;line-height:1.2}.bt-steel-copy p {font-size:.81rem;color:#dce8f6}
.bt-steel-shine {position:absolute;inset:-60% -80%;z-index:1;transform:rotate(25deg) translateX(-120%);background:linear-gradient(90deg,transparent 44%,#ffffff20 50%,transparent 56%);animation:steelLight 8s ease-in-out infinite;pointer-events:none}
@keyframes steelLight {0%,15% {transform:rotate(25deg) translateX(-120%)}70%,100% {transform:rotate(25deg) translateX(120%)}}
@media(max-width:700px){.bt-steel {height:300px}.bt-login-title {font-size:1.8rem}.st-key-bti_login_form {padding:15px}.bt-kpi-value {font-size:1.2rem}}
@media(prefers-reduced-motion:reduce){.bt-steel-shine{animation:none}.bt-kpi{transition:none}}

/* BRIGHT TECH PEARL WHITE + ROYAL BLUE PREMIUM LIGHT THEME */
:root {color-scheme:light!important}
.stApp, [data-testid="stAppViewContainer"] {background:linear-gradient(135deg,#f9fbff 0%,#edf5ff 55%,#f8fbff 100%)!important;color:#172b4d!important}
section[data-testid="stSidebar"] {background:linear-gradient(180deg,#ffffff,#edf5ff)!important;border-right:1px solid #dbe7f6!important;box-shadow:4px 0 22px #123d7010!important}
section[data-testid="stSidebar"] * {color:#234263!important}
section[data-testid="stSidebar"] [role="radiogroup"] label {border:1px solid transparent!important;transition:all .2s ease}
section[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background:#dbeafe!important;border-color:#b5d1fa!important;box-shadow:inset 3px 0 #2563eb!important}
section[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:#eff6ff!important}
.bt-header {background:linear-gradient(110deg,#ffffff,#eaf3ff)!important;color:#163b70!important;border:1px solid #dce8f8!important;box-shadow:0 10px 30px #244f8210!important}
.bt-header strong {color:#143c78!important}.bt-header small {color:#56718e!important}
.bt-kpi {background:linear-gradient(145deg,#ffffff,#fafdff)!important;border:1px solid #d9e7f6!important;box-shadow:0 10px 25px #2b5e9510!important;border-radius:18px!important;border-top:3px solid #8cb9f2!important}
.bt-kpi:hover {border-color:#93c5fd!important;box-shadow:0 16px 35px #2563eb20!important}
.bt-kpi-label {color:#5e7591!important}.bt-kpi-value {color:#123965!important}.bt-kpi-note {color:#7589a1!important}
.bt-section {color:#163d75!important;border-left-color:#2563eb!important}
.bt-pill {background:#dbeafe!important;color:#1d4ed8!important;border:1px solid #bfdbfe!important}
[data-testid="stMetric"] {background:#fff!important;border:1px solid #e0eaf7!important;border-radius:14px!important;padding:14px!important;box-shadow:0 6px 18px #214f8110!important}
[data-testid="stMetricLabel"] * {color:#526c89!important}
[data-testid="stMetricValue"] * {color:#183b6b!important}
[data-testid="stDataFrame"], [data-testid="stPlotlyChart"] {border-radius:14px!important;overflow:hidden}
[data-testid="stTabs"] button[aria-selected="true"] {color:#1d4ed8!important;border-bottom-color:#2563eb!important}
.stButton button[kind="primary"], [data-testid="stDownloadButton"] button[kind="primary"] {background:linear-gradient(105deg,#1d4ed8,#3b82f6)!important;border:0!important;color:white!important;box-shadow:0 7px 17px #2563eb25!important;border-radius:10px!important}
.stButton button:hover, [data-testid="stDownloadButton"] button:hover {border-color:#60a5fa!important;box-shadow:0 6px 18px #2563eb20!important}
.st-key-bti_login_shell {background:#ffffff!important;border:1px solid #d9e7f6!important;box-shadow:0 25px 65px #1c4c851a!important}
.bt-steel {background:linear-gradient(135deg,#dbeafe,#9fc5f8)!important;color:#133d73!important}
.bt-steel-copy {background:linear-gradient(0deg,#ffffffee,#ffffffc9)!important;padding:18px!important;border-radius:15px!important;left:18px!important;right:18px!important;bottom:18px!important}
.bt-steel-copy strong {color:#123c70!important}.bt-steel-copy p {color:#4c6888!important}
.bt-steel-photo {opacity:.68!important}
@media(max-width:700px){.bt-header{padding:12px!important}.bt-kpi{min-height:95px!important}}

/* FORCE LIGHT BUTTONS AND INPUTS EVEN WHEN THE BASE THEME IS DARK */
.stApp [data-testid="stButton"] button, .stApp [data-testid="stDownloadButton"] button,
.stApp [data-testid="stFormSubmitButton"] button {
  background:#FFFFFF!important;color:#1E40AF!important;
  border:1px solid #BFD5F2!important;border-radius:10px!important;
  box-shadow:0 3px 10px rgba(37,99,235,.08)!important;
}
.stApp [data-testid="stButton"] button p, .stApp [data-testid="stDownloadButton"] button p {color:inherit!important}
.stApp [data-testid="stButton"] button:hover, .stApp [data-testid="stDownloadButton"] button:hover {background:#EFF6FF!important;color:#1D4ED8!important}
.stApp [data-testid="stButton"] button[kind="primary"], .stApp [data-testid="stDownloadButton"] button[kind="primary"] {
  background:linear-gradient(100deg,#2563EB,#3B82F6)!important;color:#FFFFFF!important;border:none!important;
}
.stApp [data-testid="stButton"] button[kind="primary"] p {color:#FFFFFF!important}
.stApp [data-testid="stRadio"] label, .stApp [data-testid="stCheckbox"] label {color:#25466B!important}
.stApp [data-testid="stRadio"] [data-baseweb="radio"] > div:first-child {background:#FFFFFF!important;border-color:#93B4D8!important}
.stApp input, .stApp textarea, .stApp [data-baseweb="select"] > div {background:#FFFFFF!important;color:#183B63!important;border-color:#D5E4F4!important}
.stApp [data-testid="stPlotlyChart"] {background:#FFFFFF!important;border:1px solid #E1EBF7!important;box-shadow:0 6px 20px #184a8010!important}

/* FINAL WHITE SURFACES: BLACK TEXT, NO DARK PANELS */
.stApp,[data-testid="stAppViewContainer"],.main,[data-testid="stMain"] {background:#FFFFFF!important;color:#111827!important}
section[data-testid="stSidebar"] {background:#FFFFFF!important}
.bt-header,.bt-kpi,.st-key-bti_login_shell {background:#FFFFFF!important;color:#111827!important}
.bt-header strong,.bt-kpi-value,.bt-section {color:#111827!important}
.stApp [data-testid="stButton"] button:not([kind="primary"]),
.stApp [data-testid="stDownloadButton"] button:not([kind="primary"]) {background:#FFFFFF!important;color:#111827!important}
.stApp [data-testid="stButton"] button:not([kind="primary"]) p {color:#111827!important}
.stApp [data-testid="stRadio"] label,.stApp [data-testid="stRadio"] label p {color:#111827!important}
.stApp [data-testid="stPlotlyChart"],.stApp [data-testid="stPlotlyChart"] > div {background:#FFFFFF!important}
</style>''', unsafe_allow_html=True)


def fmt_inr_int(val):
    n = int(round(val or 0)); sign = '-' if n < 0 else ''
    s = str(abs(n))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]; parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:]); head = head[:-2]
        if head: parts.insert(0, head)
        s = ','.join(parts) + ',' + tail
    return f'{sign}₹{s}'


def fmt_inr_compact(val):
    v = float(val or 0); a = abs(v)
    if a >= 1e7: x = f'{a/1e7:.1f}Cr'
    elif a >= 1e5: x = f'{a/1e5:.1f}L'
    elif a >= 1e3: x = f'{a/1e3:.0f}K'
    else: x = f'{a:.0f}'
    return ('-₹' if v < 0 else '₹') + x.replace('.0Cr','Cr').replace('.0L','L')


def fmt_day_label(v):
    try: return (datetime.strptime(v,'%Y-%m-%d') if isinstance(v,str) else v).strftime('%d %b')
    except Exception: return str(v)


def fmt_month_label(v):
    try: return datetime.strptime(str(v),'%Y-%m').strftime('%b %Y')
    except ValueError: return str(v)


def parse_code_number(code):
    m = re.search(r'(\d+)$', str(code or '').strip())
    return int(m.group(1)) if m else 0


def generate_unique_batch_code(db):
    existing = db.query(DispatchBalanceBatch.batch_code).all()
    return f'{max((parse_code_number(c) for (c,) in existing),default=0)+1:04d}'


def ensure_sqlite_columns():
    if engine.dialect.name != 'sqlite': return
    with engine.begin() as conn:
        hdr = [r[1] for r in conn.execute(text('PRAGMA table_info(daily_report_headers)'))]
        if hdr and 'bright_bar_size' not in hdr:
            conn.execute(text("ALTER TABLE daily_report_headers ADD COLUMN bright_bar_size VARCHAR DEFAULT ''"))
        cols = [r[1] for r in conn.execute(text('PRAGMA table_info(dispatch_balance_batches)'))]
        if cols and 'batch_code' not in cols:
            conn.execute(text("ALTER TABLE dispatch_balance_batches ADD COLUMN batch_code VARCHAR DEFAULT ''"))
        if cols:
            rows = conn.execute(text('SELECT id,batch_code FROM dispatch_balance_batches ORDER BY id ASC')).fetchall()
            seq = 0; used = set()
            for _, code in rows:
                n = parse_code_number(code)
                if n:
                    used.add(f'{n:04d}'); seq = max(seq,n)
            for bid, code in rows:
                n = parse_code_number(code); norm = f'{n:04d}' if n else ''
                if not norm or norm != (code or '').strip():
                    if norm and norm not in used and str(code or '').isdigit():
                        used.add(norm); new = norm
                    else:
                        seq += 1
                        while f'{seq:04d}' in used: seq += 1
                        new = f'{seq:04d}'; used.add(new)
                    conn.execute(text('UPDATE dispatch_balance_batches SET batch_code=:c WHERE id=:id'),{'c':new,'id':bid})


def show_table(df, col_cfg=None, height='content'):
    st.dataframe(df, use_container_width=True, hide_index=True, column_config=col_cfg, height=height or 'content')


def show_chart(fig):
    # Explicit Plotly colors override Streamlit/browser dark-mode templates.
    fig.update_layout(
        template='plotly_white',
        paper_bgcolor='#FFFFFF', plot_bgcolor='#FFFFFF',
        font=dict(color='#233B57', family='Arial'),
        legend=dict(font=dict(color='#233B57'), bgcolor='rgba(255,255,255,0)'),
        xaxis=dict(color='#506987', gridcolor='#E8EFF8', zerolinecolor='#D7E4F3'),
        yaxis=dict(color='#506987', gridcolor='#E8EFF8', zerolinecolor='#D7E4F3'),
    )
    st.plotly_chart(fig, use_container_width=True, theme=None)


def section(title):
    st.markdown(f'<div class="bt-section">{html.escape(title)}</div>',unsafe_allow_html=True)


def kpi(label,value,note='',color=None):
    style = f'style="color:{color}"' if color else ''
    st.markdown(f'<div class="bt-kpi"><div class="bt-kpi-label">{html.escape(str(label))}</div><div class="bt-kpi-value" {style}>{html.escape(str(value))}</div><div class="bt-kpi-note">{html.escape(str(note))}</div></div>',unsafe_allow_html=True)


def seed_masters(db):
    if db.query(AppUser).count() == 0:
        db.add_all([AppUser(username='admin',password_hash=hash_password('admin123'),role='admin',is_active=True),AppUser(username='user1',password_hash=hash_password('user123'),role='user',is_active=True)])
    for name,wage in [('PEELING OPERATORS',650.),('CG OPERATOR',620.),('DRAW OPERATOR',600.),('HELPER',450.),('FITTER',680.)]:
        if not db.query(DesignationMaster).filter_by(name=name).first(): db.add(DesignationMaster(name=name,min_wage_per_day=wage))
    for name,kind in [('PELLING M/C-1','Production'),('PELLING M/C-2','Production'),('CG M/C-1','Production'),('CG M/C-2','Production'),('CG M/C-3','Production'),('DRAW BENCH M/C','Production'),('HYDRA CRANE','Vehicle')]:
        if not db.query(MachineMaster).filter_by(name=name).first(): db.add(MachineMaster(name=name,machine_type=kind))
    for name,unit,rate in [('Drawing Soap','kg',140.),('Acid / Pickling','L',45.),('Peeling Inserts','nos',850.),('Cutting Oil','L',160.)]:
        if not db.query(ConsumableMaster).filter_by(name=name).first(): db.add(ConsumableMaster(name=name,unit=unit,admin_rate=rate))
    for label in ['EN8D 16mm','EN8D 25mm','EN1A 16mm','20MnCr5 32mm']:
        if not db.query(SizeMaster).filter_by(label=label).first(): db.add(SizeMaster(label=label,category='Both'))
    db.commit()


def seed_last_3_months_dummy_data(db):
    # Explicit admin-only test action. No automatic sample writes on startup.
    samples = [
        (date(2026,10,5),'ARJAS','P+R','EN8D 25mm','EN8D 25mm',22.,57000.,20.2,20.2,73500.,1.8,.4,38000.,4800.,1500.,1200.,600.,6,14.,18.),
        (date(2026,10,14),'JSW','P+G','EN1A 16mm','EN1A 16mm',18.,56000.,16.5,14.,72000.,1.5,.3,37000.,4300.,1350.,900.,400.,5,10.,15.),
        (date(2026,10,24),'MMF','D+R','20MnCr5 32mm','20MnCr5 32mm',24.,59000.,22.,22.,76000.,2.,.4,39000.,5200.,1650.,1400.,800.,7,16.,20.),
        (date(2026,11,4),'VENKADACHALAM','D+G','EN8D 16mm','EN8D 16mm',20.,57500.,18.4,16.,74500.,1.6,.3,38000.,4600.,1450.,1100.,500.,6,12.,16.),
        (date(2026,11,15),'ARJAS','P+R','EN8D 25mm','EN8D 25mm',26.,58000.,24.,24.,75000.,2.,.5,38500.,5500.,1750.,1600.,900.,8,18.,22.),
        (date(2026,11,26),'DIRECT SALE','D+S','EN1A 16mm','EN1A 16mm',15.,56500.,13.8,13.8,71000.,1.2,.3,36500.,3900.,1200.,750.,350.,4,8.,12.),
        (date(2026,12,6),'JSW','P+G','20MnCr5 32mm','20MnCr5 32mm',21.,58500.,19.3,19.3,75500.,1.7,.4,38500.,4950.,1550.,1250.,700.,6,14.,18.),
        (date(2026,12,16),'MMF','D+R','EN8D 25mm','EN8D 25mm',25.,58000.,23.,20.,74800.,2.,.4,38000.,5400.,1700.,1500.,850.,7,16.,21.),
        (date(2026,12,24),'VENKADACHALAM','P+R','EN8D 16mm','EN8D 16mm',19.,57000.,17.5,17.5,74000.,1.5,.3,37500.,4500.,1400.,1050.,650.,6,11.,15.),
    ]
    for (rep_dt,cust,proc,b_sz,r_sz,rm_mt,rm_rt,fin_mt,disp_mt,sell_rt,p_scrap,e_scrap,s_rt,eb_amt,hyd_dsl,cons_cost,veh_mnt,hc,cons_qty,m_hrs) in samples:
        if db.query(DailyReportHeader).filter_by(report_date=rep_dt,rm_grade_size=b_sz).first(): continue
        workers_cost = hc*620.; scrap_credit=(p_scrap+e_scrap)*s_rt
        total_cost=max(rm_mt*rm_rt+workers_cost+cons_cost+eb_amt+hyd_dsl+veh_mnt-scrap_credit,0.)
        unit_cost=total_cost/fin_mt if fin_mt>0 else 0.
        hdr=DailyReportHeader(report_date=rep_dt,rm_grade_size=b_sz,bright_bar_size=r_sz,rm_issued_mt=rm_mt,rm_rate_per_mt=rm_rt,finished_qty_mt=fin_mt,eb_units=580.,solar_units=160.,d4_shed_units=600.,ho_units=110.,export_to_eb_units=30.,eb_amount_per_day=eb_amt,hydra_hours=3.,hydra_meter_reading=5900.,hydra_diesel_cost=hyd_dsl,maintenance_cost=veh_mnt,maintenance_notes=f'HYDRA CRANE[₹{veh_mnt},2.0h,Fitters,Service]',peeled_scrap_mt=p_scrap,end_cut_scrap_mt=e_scrap,scrap_rate_per_mt=s_rt,sales_value=disp_mt*sell_rt)
        db.add(hdr);db.flush()
        db.add(DailyWorkerEntry(report_id=hdr.id,designation='PEELING OPERATORS',headcount=hc,wage_per_day=620.))
        db.add(DailyMachineEntry(report_id=hdr.id,machine_name='PELLING M/C-1',qty_mt=fin_mt,running_hours=m_hrs,remark='Auto 3M entry'))
        db.add(DailyConsumableEntry(report_id=hdr.id,consumable_name='Drawing Soap',qty=cons_qty,rate=cons_cost/cons_qty))
        db.add(DailyStockDispatchEntry(report_id=hdr.id,section='DISPATCH',process_name=proc,customer_name=cust,dispatch_on_date=disp_mt))
        db.add(DispatchBalanceBatch(batch_code=generate_unique_batch_code(db),report_id=hdr.id,customer_name=cust,process_name=proc,bright_bar_size=r_sz,produced_mt=fin_mt,dispatched_mt=disp_mt,unit_cost_per_mt=unit_cost,selling_rate_per_mt=sell_rt,status='CLOSED' if fin_mt-disp_mt<=.0001 else 'OPEN'))
    db.commit()


def get_report_customers_processes(rep):
    custs=sorted({s.customer_name for s in rep.stock_rows if s.customer_name})
    procs=sorted({s.process_name for s in rep.stock_rows if s.process_name})
    if not custs and rep.balance_batches: custs=sorted({b.customer_name for b in rep.balance_batches if b.customer_name})
    if not procs and rep.balance_batches: procs=sorted({b.process_name for b in rep.balance_batches if b.process_name})
    return ', '.join(custs) if custs else '-', ', '.join(procs) if procs else '-'


def compute_report_pnl(rep):
    if rep is None:return {}
    rm_cost=(rep.rm_issued_mt or 0.)*(rep.rm_rate_per_mt or 0.)
    headcount=sum(w.headcount or 0 for w in rep.worker_rows)
    workers_cost=sum((w.headcount or 0)*(w.wage_per_day or 0.) for w in rep.worker_rows)
    consumables_cost=sum((c.qty or 0.)*(c.rate or 0.) for c in rep.consumable_rows)
    scrap_mt=(rep.peeled_scrap_mt or 0.)+(rep.end_cut_scrap_mt or 0.)
    scrap_credit=scrap_mt*(rep.scrap_rate_per_mt or 0.)
    total_cost=max(rm_cost+workers_cost+consumables_cost+(rep.eb_amount_per_day or 0.)+(rep.hydra_diesel_cost or 0.)+(rep.maintenance_cost or 0.)-scrap_credit,0.)
    fin_mt=rep.finished_qty_mt or 0.
    unit_cost=total_cost/fin_mt if fin_mt>0 else 0.
    batch=rep.balance_batches[0] if rep.balance_batches else None
    batch_code=f'{parse_code_number(batch.batch_code):04d}' if batch and parse_code_number(batch.batch_code)>0 else '-'
    dispatched_mt=sum(b.dispatched_mt or 0. for b in rep.balance_batches) if rep.balance_batches else fin_mt
    sell_rate=batch.selling_rate_per_mt if batch and batch.selling_rate_per_mt else ((rep.sales_value or 0.)/fin_mt if fin_mt>0 else 0.)
    real_settlements=[s for b in rep.balance_batches for s in b.settlements if (s.delivered_mt or 0.)>0]
    settled_mt=sum(s.delivered_mt or 0. for s in real_settlements)
    settled_income=sum((s.delivered_mt or 0.)*(s.invoice_rate_per_mt or 0.) for s in real_settlements)
    settled_pnl=sum(s.settlement_pnl or 0. for s in real_settlements)
    initial_disp_mt=max(dispatched_mt-settled_mt,0.)
    initial_sales=initial_disp_mt*sell_rate; initial_cost=initial_disp_mt*unit_cost
    total_income=initial_sales+settled_income
    dispatched_cost=initial_cost+sum((s.delivered_mt or 0.)*(s.unit_cost_per_mt or 0.) for s in real_settlements)
    net_pnl=total_income-dispatched_cost
    balance_mt=sum(max((b.produced_mt or 0.)-(b.dispatched_mt or 0.),0.) for b in rep.balance_batches)
    cust_lbl,proc_lbl=get_report_customers_processes(rep)
    return {'Code':batch_code,'Date':rep.report_date,'DayLabel':fmt_day_label(rep.report_date),'Month':rep.report_date.strftime('%Y-%m'),'MonthLabel':fmt_month_label(rep.report_date.strftime('%Y-%m')),'Year':rep.report_date.year,'Customer':cust_lbl,'Process':proc_lbl,'Black Bar':rep.rm_grade_size or '-','Bright Bar':rep.bright_bar_size or '-','Headcount':int(headcount),'Finished MT':round(fin_mt,2),'Dispatched MT':round(dispatched_mt,2),'Balance MT':round(balance_mt,2),'Scrap MT':round(scrap_mt,2),'RM Cost':round(rm_cost),'Manpower Cost':round(workers_cost),'Consumables Cost':round(consumables_cost),'EB Amount':round(rep.eb_amount_per_day or 0.),'Hydra Diesel':round(rep.hydra_diesel_cost or 0.),'Maintenance':round(rep.maintenance_cost or 0.),'Total Cost':round(total_cost),'Dispatched Cost':round(dispatched_cost),'Sales Value':round(initial_sales),'Total Income':round(total_income),'Unit Cost / MT':round(unit_cost),'Sales Profit':round(initial_sales-initial_cost),'Settlement P&L':round(settled_pnl),'P&L':round(net_pnl),'Status':'PROFIT' if net_pnl>=0 else 'LOSS'}


def show_party_history_popup(name,history):
    cols=['Code','Date','Process','Bright Bar','Finished MT','Dispatched MT','Balance MT','Total Income','Dispatched Cost','Sales Profit','Settlement P&L','P&L','Status']
    if hasattr(st,'dialog'):
        @st.dialog(f'{name} | Sales History',width='large')
        def _dlg():
            a,b,c,d=st.columns(4)
            a.metric('Orders',len(history));b.metric('Sales',fmt_inr_compact(history['Total Income'].sum()));c.metric('Disp Cost',fmt_inr_compact(history['Dispatched Cost'].sum()));d.metric('Net P&L',fmt_inr_compact(history['P&L'].sum()))
            show_table(history[cols],height=340)
        _dlg()
    else:
        with st.expander(f'{name} | Sales History',expanded=True):show_table(history[cols],height=300)


def excel_bytes(df):
    out=io.BytesIO()
    with pd.ExcelWriter(out,engine='openpyxl') as writer:
        df.to_excel(writer,index=False,sheet_name='Bright Tech Report')
    return out.getvalue()


def render_overview(db):
    reps=[r for r in db.query(DailyReportHeader).order_by(DailyReportHeader.report_date.asc(),DailyReportHeader.id.asc()).all() if r is not None]
    if not reps:st.info('No reports saved yet.');return
    df=pd.DataFrame([x for x in (compute_report_pnl(r) for r in reps) if x])
    a,b,c,d=st.columns([.9,1.1,1.3,1.8])
    year=a.selectbox('Year',['All']+[str(y) for y in sorted(df['Year'].unique())])
    month=b.selectbox('Month',['All']+sorted(df['Month'].unique()))
    customers=sorted({x.strip() for v in df['Customer'] for x in str(v).split(',') if x.strip() and x.strip()!='-'})
    customer=c.selectbox('Customer',['All']+customers)
    query=d.text_input('Search',placeholder='0001, EN8D, JSW...').strip().lower()
    flt=df.copy()
    if year!='All':flt=flt[flt['Year']==int(year)]
    if month!='All':flt=flt[flt['Month']==month]
    if customer!='All':flt=flt[flt['Customer'].apply(lambda v:customer in [x.strip() for x in str(v).split(',')])]
    if query:flt=flt[flt.apply(lambda r:query in ' '.join(str(v) for v in r.values).lower(),axis=1)]
    if flt.empty:st.warning('No matching records.');return
    batches=db.query(DispatchBalanceBatch).all()
    open_batches=[b for b in batches if max((b.produced_mt or 0.)-(b.dispatched_mt or 0.),0.)>.0001]
    open_mt=sum(max((b.produced_mt or 0.)-(b.dispatched_mt or 0.),0.) for b in open_batches)
    total_income=float(flt['Total Income'].sum());net=float(flt['P&L'].sum())
    produced=float(flt['Finished MT'].sum());dispatched=float(flt['Dispatched MT'].sum())
    scrap=float(flt['Scrap MT'].sum());rm=float(flt['RM Cost'].sum())
    raw_mt=sum((r.rm_issued_mt or 0.) for r in reps if r.report_date in set(flt['Date']))
    efficiency=100*produced/raw_mt if raw_mt>0 else 0.
    kpis=[('TOTAL SALES',fmt_inr_compact(total_income),'Filtered period',None),('NET PROFIT' if net>=0 else 'NET LOSS',fmt_inr_compact(net),'Sales minus dispatched cost','#059669' if net>=0 else '#dc2626'),('PRODUCTION',f'{produced:,.1f} MT','Finished bright bar',None),('DISPATCHED',f'{dispatched:,.1f} MT','Selected reports',None),('OPEN BALANCE',f'{open_mt:,.1f} MT',f'{len(open_batches)} pending batches',None),('HEADCOUNT',str(int(flt['Headcount'].sum())),'Sum of report headcounts',None),('CONSUMABLES',fmt_inr_compact(flt['Consumables Cost'].sum()),'Material consumables',None),('SETTLEMENT P&L',fmt_inr_compact(flt['Settlement P&L'].sum()),'Delivery adjustments',None)]
    for start in (0,4):
        cols=st.columns(4)
        for col,(label,value,note,color) in zip(cols,kpis[start:start+4]):
            with col:kpi(label,value,note,color)
    section('Production performance')
    x,y,z=st.columns(3)
    x.metric('Production efficiency',f'{efficiency:.1f}%',help='Finished MT divided by raw material issued MT for matching dates; date-level approximation.')
    y.metric('Scrap / Finished',f'{(scrap/produced*100 if produced else 0):.1f}%')
    z.metric('Average production cost / MT',fmt_inr_int(flt['Total Cost'].sum()/produced if produced else 0))
    day=flt.groupby('Date',as_index=False)[['Total Income','P&L','Finished MT','Dispatched MT','Total Cost','Dispatched Cost']].sum().sort_values('Date')
    day['DayLabel']=day['Date'].apply(fmt_day_label)
    day['Daily Profit']=day['P&L'].clip(lower=0)
    left,right=st.columns([1.5,1],gap='medium')
    with left:
        section('Daily sales and profit')
        m=day.melt(id_vars='DayLabel',value_vars=['Total Income','Daily Profit'],var_name='Metric',value_name='Amount')
        m['Metric']=m['Metric'].replace({'Total Income':'Sales'})
        fig=px.bar(m,x='DayLabel',y='Amount',color='Metric',barmode='group',template='plotly_white',color_discrete_map={'Sales':'#2772b7','Daily Profit':'#13a77a'},height=370)
        fig.update_layout(margin=dict(l=5,r=5,t=18,b=0),legend=dict(orientation='h',y=1.13))
        show_chart(fig)
    with right:
        section('Customer profitability')
        names=sorted({c.strip() for v in flt['Customer'] for c in str(v).split(',') if c.strip() and c.strip()!='-'})
        with st.container(height=370,border=True):
            for i,name in enumerate(names):
                hist=flt[flt['Customer'].apply(lambda v:name in [x.strip() for x in str(v).split(',')])]
                val=float(hist['P&L'].sum());l,r=st.columns([1.4,1])
                if l.button(name,key=f'party_pop_{i}_{name}',use_container_width=True):show_party_history_popup(name,hist)
                r.markdown(f'<p style="text-align:right;font-weight:800;color:{"#059669" if val>=0 else "#dc2626"}">{fmt_inr_compact(val)}</p>',unsafe_allow_html=True)
    left,right=st.columns(2,gap='medium')
    with left:
        section('Sales trend')
        mode=st.radio('Sales View',['Day','Month','Year'],horizontal=True,key='sales_trend_mode')
        if mode=='Day':trend=day.rename(columns={'DayLabel':'Period'})[['Period','Total Income']]
        elif mode=='Month':
            trend=flt.groupby('Month',as_index=False)['Total Income'].sum().sort_values('Month');trend['Period']=trend['Month'].apply(fmt_month_label)
        else:
            trend=flt.groupby('Year',as_index=False)['Total Income'].sum().sort_values('Year');trend['Period']=trend['Year'].astype(str)
        fig=px.line(trend,x='Period',y='Total Income',markers=True,template='plotly_white',height=350,color_discrete_sequence=['#2875b8'])
        fig.update_layout(margin=dict(l=5,r=5,t=18,b=0));show_chart(fig)
    with right:
        section('Cost distribution')
        mix=pd.DataFrame({'Head':['RM','Manpower','Consumables','EB','Hydra','Maintenance'],'Amount':[float(flt[c].sum()) for c in ['RM Cost','Manpower Cost','Consumables Cost','EB Amount','Hydra Diesel','Maintenance']]})
        mix=mix[mix['Amount']>0]
        if not mix.empty:
            fig=px.pie(mix,names='Head',values='Amount',hole=.55,template='plotly_white',height=350)
            fig.update_layout(margin=dict(l=5,r=5,t=18,b=0),legend=dict(orientation='h',y=-.1));show_chart(fig)
        else:st.info('No costs for selection.')
    section('Production vs Dispatch')
    trend=day.melt(id_vars='DayLabel',value_vars=['Finished MT','Dispatched MT'],var_name='Metric',value_name='MT')
    fig=px.bar(trend,x='DayLabel',y='MT',color='Metric',barmode='group',template='plotly_white',height=310,color_discrete_sequence=['#2768ad','#13a77a'])
    fig.update_layout(margin=dict(l=5,r=5,t=18,b=0));show_chart(fig)
    section('Open pending batches')
    if open_batches:
        ob=pd.DataFrame([{'Code':b.batch_code,'Customer':b.customer_name,'Process':b.process_name,'Bright Bar':b.bright_bar_size,'Balance MT':round(max((b.produced_mt or 0.)-(b.dispatched_mt or 0.),0.),2),'Status':'OPEN'} for b in open_batches])
        show_table(ob,height=220)
    else:st.success('All batches fully dispatched.')
    section('Report details')
    columns=['Code','Date','Customer','Process','Bright Bar','Finished MT','Dispatched MT','Balance MT','Headcount','Total Income','Dispatched Cost','Sales Profit','Settlement P&L','P&L','Status']
    show_table(flt[columns],height=300)
    a,b=st.columns(2)
    a.download_button('Download CSV',flt.to_csv(index=False).encode('utf-8'),'bright_tech_daily.csv','text/csv',type='primary',use_container_width=True)
    b.download_button('Download Excel',excel_bytes(flt),'bright_tech_daily.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',use_container_width=True)
    section('Monthly management summary')
    monthly=flt.groupby('Month',as_index=False)[['Finished MT','Dispatched MT','Total Income','Total Cost','P&L']].sum().sort_values('Month')
    monthly['Month']=monthly['Month'].apply(fmt_month_label)
    show_table(monthly)
    st.download_button('Export monthly summary (Excel)',excel_bytes(monthly),'bright_tech_monthly_summary.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')


def render_delivery_settlement(db):
    section('Delivery & Settlement')
    if st.session_state.get('last_settlement_msg'):st.success(st.session_state['last_settlement_msg'])
    batches=db.query(DispatchBalanceBatch).order_by(DispatchBalanceBatch.id.desc()).all()
    logs=db.query(DispatchSettlementLog).filter(DispatchSettlementLog.delivered_mt>0).order_by(DispatchSettlementLog.id.desc()).all()
    a,b,c=st.columns([1.2,1.2,1.6])
    customer=a.selectbox('Customer',['All']+sorted({x.customer_name for x in batches if x.customer_name}),key='ds_cust')
    status=b.selectbox('Status',['All','OPEN','CLOSED'],key='ds_status')
    search=c.text_input('Search',placeholder='0001, size...',key='ds_search').strip().lower()
    pending=[]
    for batch in batches:
        rem=max((batch.produced_mt or 0.)-(batch.dispatched_mt or 0.),0.)
        if rem<=.0001:continue
        if customer!='All' and batch.customer_name!=customer:continue
        if status!='All' and batch.status!=status:continue
        blob=f'{batch.batch_code} {batch.customer_name} {batch.process_name} {batch.bright_bar_size}'.lower()
        if search and search not in blob:continue
        pending.append((batch,rem))
    a,b,c=st.columns(3)
    a.metric('Pending batches',len(pending));b.metric('Pending MT',f'{sum(rem for _,rem in pending):.2f}');c.metric('Delivered entries',len(logs))
    section('Pending balance')
    if pending:
        show_table(pd.DataFrame([{'Code':x.batch_code,'Date':x.report.report_date if x.report else None,'Customer':x.customer_name,'Process':x.process_name,'Size':x.bright_bar_size,'Balance MT':round(rem,2),'Rate/MT':round(x.selling_rate_per_mt or 0.)} for x,rem in pending]))
        opts={f'#{x.batch_code} | {x.customer_name} | {rem:.2f} MT':x for x,rem in pending}
        pick=st.selectbox('Batch',list(opts),key='ds_pick');batch=opts[pick]
        rem=max((batch.produced_mt or 0.)-(batch.dispatched_mt or 0.),0.)
        a,b,c=st.columns(3)
        mt=a.number_input('Delivering (MT)',min_value=0.,max_value=float(rem),value=float(rem),step=.05,key=f'ds_mt_{batch.id}')
        rate=b.number_input('Rate / MT (₹)',min_value=0.,value=float(batch.selling_rate_per_mt or 74000.),step=500.,key=f'ds_rt_{batch.id}')
        dt=c.date_input('Delivery Date',value=date.today(),key=f'ds_dt_{batch.id}')
        if st.button('Confirm Delivery',type='primary',key=f'ds_btn_{batch.id}') and mt>0:
            try:
                sales=mt*rate;unit=float(batch.unit_cost_per_mt or 0.);pnl=sales-mt*unit
                batch.dispatched_mt=round((batch.dispatched_mt or 0.)+mt,3)
                new_rem=max((batch.produced_mt or 0.)-batch.dispatched_mt,0.)
                batch.selling_rate_per_mt=rate;batch.closed_date=dt
                batch.closed_sales_value=round((batch.closed_sales_value or 0.)+sales,2)
                batch.closed_pnl=round((batch.closed_pnl or 0.)+pnl,2)
                batch.status='CLOSED' if new_rem<=.0001 else 'OPEN'
                db.add(DispatchSettlementLog(batch_id=batch.id,batch_code=batch.batch_code,settlement_date=dt,delivered_mt=round(mt,3),remaining_mt_after=round(new_rem,3),invoice_rate_per_mt=rate,unit_cost_per_mt=unit,settlement_pnl=round(pnl,2)))
                db.commit();st.session_state['last_settlement_msg']=f'Delivered {mt:.2f} MT (#{batch.batch_code}) | P&L: {fmt_inr_int(pnl)}';st.rerun()
            except Exception as exc:db.rollback();st.error(f'Save failed: {exc}')
    else:st.info('No pending balance.')
    section('Delivered history')
    hist=[{'Code':x.batch_code,'Date':x.settlement_date,'Delivered MT':round(x.delivered_mt or 0.,2),'Balance MT':round(x.remaining_mt_after or 0.,2),'Rate/MT':round(x.invoice_rate_per_mt or 0.),'P&L':round(x.settlement_pnl or 0.)} for x in logs if not search or search in f'{x.batch_code} {x.settlement_date}'.lower()]
    if hist:
        frame=pd.DataFrame(hist);show_table(frame)
        st.download_button('Export settlement history (Excel)',excel_bytes(frame),'settlement_history.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    else:st.info('No deliveries yet.')


def render_machine_summary(db):
    section('Machine performance')
    reps=[r for r in db.query(DailyReportHeader).order_by(DailyReportHeader.report_date.asc(),DailyReportHeader.id.asc()).all() if r is not None]
    if not reps:st.info('No reports yet.');return
    dates=sorted({r.report_date for r in reps});a,b,c=st.columns([1.2,1.2,1.6])
    selected=a.selectbox('On Date',dates,index=len(dates)-1,key='ms_dt')
    machines=['All']+sorted({m.machine_name for r in reps for m in r.machine_rows})
    machine=b.selectbox('Machine',machines,key='ms_m')
    search=c.text_input('Search',placeholder='Machine, customer, size...',key='ms_q').strip().lower()
    till=[r for r in reps if r.report_date<=selected];on=[r for r in reps if r.report_date==selected]
    def collect(records):
        out={}
        for r in records:
            cust,_=get_report_customers_processes(r)
            lbl=f'{cust}: {r.rm_grade_size or "-"} -> {r.bright_bar_size or "-"}'
            for m in r.machine_rows:
                if machine!='All' and m.machine_name!=machine:continue
                d=out.setdefault((r.report_date,m.machine_name),{'qty':0.,'hrs':0.,'mats':set()})
                d['qty']+=float(m.qty_mt or 0.);d['hrs']+=float(m.running_hours or 0.);d['mats'].add(lbl)
        return out
    on_map=collect(on);till_map=collect(till);totals={}
    for (_,name),d in till_map.items():
        x=totals.setdefault(name,{'qty':0.,'hrs':0.});x['qty']+=d['qty'];x['hrs']+=d['hrs']
    rows=[]
    for (dt,name),d in sorted(till_map.items()):
        mats=' | '.join(sorted(d['mats']))
        if search and search not in f'{dt} {name} {mats}'.lower():continue
        today=on_map.get((dt,name),{'qty':0.,'hrs':0.});total=totals[name]
        rows.append({'Date':dt,'Machine':name,'Materials':mats,'On Date MT':round(today['qty'],2),'On Date Hrs':round(today['hrs'],1),'Till Date MT':round(total['qty'],2),'Till Date Hrs':round(total['hrs'],1),'MT/Hr':round(total['qty']/total['hrs'],2) if total['hrs']>0 else 0.})
    if not rows:st.info('No matching rows.');return
    frame=pd.DataFrame(rows)
    a,b,c=st.columns(3)
    a.metric('Machine entries',len(frame));b.metric('Running hours',f'{sum(x["hrs"] for x in totals.values()):.1f}');c.metric('Production MT',f'{sum(x["qty"] for x in totals.values()):.1f}')
    section('Machine-wise production')
    graph=pd.DataFrame([{'Machine':name,'MT':d['qty'],'Hours':d['hrs'],'MT/Hr':d['qty']/d['hrs'] if d['hrs']>0 else 0.} for name,d in totals.items()])
    fig=px.bar(graph.sort_values('MT',ascending=False),x='Machine',y='MT',color='MT/Hr',template='plotly_white',height=260,color_continuous_scale='Blues')
    fig.update_traces(width=0.42)
    fig.update_layout(
        margin=dict(l=10,r=10,t=15,b=30),
        bargap=0.45,
        paper_bgcolor='#FFFFFF',plot_bgcolor='#FFFFFF',
        font=dict(color='#000000',size=11),
        xaxis=dict(title='',tickfont=dict(size=10,color='#000000')),
        yaxis=dict(title='Production (MT)',tickfont=dict(size=10,color='#000000')),
        coloraxis_colorbar=dict(title='MT/Hr',thickness=10,len=0.7),
    )
    show_chart(fig)
    section('Machine report')
    show_table(frame)
    a,b=st.columns(2)
    a.download_button('Export Machine CSV',frame.to_csv(index=False).encode('utf-8'),f'machine_{selected}.csv','text/csv',type='primary',use_container_width=True)
    b.download_button('Export Machine Excel',excel_bytes(frame),f'machine_{selected}.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',use_container_width=True)


def render_admin_masters(db):
    section('Admin Masters')
    st.caption(f'Database: `{DB_PATH}`')
    with st.expander('Test data tools (use only in a test database)',expanded=False):
        st.warning('This inserts sample transactions into the current database. Do not use on live factory data.')
        confirm=st.checkbox('I understand sample transactions will be saved',key='seed_confirm')
        if st.button('Seed Dummy Data (Oct–Dec 2026)',disabled=not confirm,type='primary'):
            seed_last_3_months_dummy_data(db);st.success('Sample records added where missing.');st.rerun()
    tabs=st.tabs(['Users','Designations','Machines','Consumables','Masters','Batches & Reports'])
    with tabs[0]:
        show_table(pd.DataFrame([{'ID':u.id,'User ID':u.username,'Role':u.role,'Active':u.is_active} for u in db.query(AppUser).order_by(AppUser.id.asc()).all()]))
    with tabs[1]:
        show_table(pd.DataFrame([{'Designation':d.name,'Wage / Day':round(d.min_wage_per_day or 0.)} for d in db.query(DesignationMaster).order_by(DesignationMaster.name.asc()).all()]))
    with tabs[2]:
        show_table(pd.DataFrame([{'Name':m.name,'Type':m.machine_type} for m in db.query(MachineMaster).order_by(MachineMaster.machine_type.asc(),MachineMaster.name.asc()).all()]))
    with tabs[3]:
        show_table(pd.DataFrame([{'Consumable':c.name,'Unit':c.unit,'Rate':round(c.admin_rate or 0.)} for c in db.query(ConsumableMaster).order_by(ConsumableMaster.name.asc()).all()]))
    with tabs[4]:
        show_table(pd.DataFrame([{'Label':s.label,'Category':s.category} for s in db.query(SizeMaster).order_by(SizeMaster.category.asc(),SizeMaster.label.asc()).all()]))
    with tabs[5]:
        batches=db.query(DispatchBalanceBatch).order_by(DispatchBalanceBatch.id.desc()).all()
        if batches:show_table(pd.DataFrame([{'ID':b.id,'Code':b.batch_code,'Customer':b.customer_name,'Process':b.process_name,'Size':b.bright_bar_size,'Prod MT':round(b.produced_mt or 0.,2),'Disp MT':round(b.dispatched_mt or 0.,2),'Status':b.status} for b in batches]))
        else:st.info('No batches yet.')


def render_daily_entry(db):
    seq=st.session_state.entry_lot_seq
    desigs=db.query(DesignationMaster).all()
    prod=[m.name for m in db.query(MachineMaster).filter_by(machine_type='Production').all()]
    vehicles=[m.name for m in db.query(MachineMaster).filter_by(machine_type='Vehicle').all()]
    cons=db.query(ConsumableMaster).all()
    sizes=[s.label for s in db.query(SizeMaster).filter(SizeMaster.category.in_(['Both','Black Bar','Bright Bar'])).all()] or ['EN8D 25mm']
    customers=[s.label for s in db.query(SizeMaster).filter_by(category='Customer').all()] or DEFAULT_CUSTOMERS
    processes=[s.label for s in db.query(SizeMaster).filter_by(category='Process').all()] or DEFAULT_PROCESSES
    section('Production & material details')
    a,b,c,d,e=st.columns(5)
    rep_date=a.date_input('Date',value=date.today(),key=f'dt_{seq}')
    cust=b.selectbox('Customer',customers,key=f'cust_{seq}')
    proc=c.selectbox('Process',processes,key=f'proc_{seq}')
    black=d.selectbox('Black Bar',sizes,key=f'bsz_{seq}')
    bright=e.selectbox('Bright Bar',sizes,key=f'rsz_{seq}')
    a,b,c,d,e=st.columns(5)
    rm_mt=a.number_input('RM Issued (MT)',min_value=0.,value=25.,step=.5,key=f'rm_{seq}')
    rm_rate=b.number_input('RM Rate/MT',min_value=0.,value=58000.,step=500.,key=f'rmr_{seq}')
    fin_mt=c.number_input('Processed MT',min_value=0.,value=23.,step=.5,key=f'fin_{seq}')
    disp_mt=d.number_input('Dispatched MT',min_value=0.,max_value=float(fin_mt) if fin_mt>0 else 9999.,value=min(10.,float(fin_mt)) if fin_mt>0 else 0.,step=.5,key=f'disp_{seq}')
    sell_rate=e.number_input('Sell Rate/MT',min_value=0.,value=74000.,step=500.,key=f'sr_{seq}')
    balance=max(fin_mt-disp_mt,0.)
    a,b,c=st.columns(3)
    a.metric('Balance MT',f'{balance:.2f}');b.metric('Production yield',f'{(fin_mt/rm_mt*100 if rm_mt else 0):.1f}%');c.metric('Dispatch value',fmt_inr_compact(disp_mt*sell_rate))
    section('Scrap')
    a,b,c=st.columns(3)
    peeled=a.number_input('Peeled Scrap MT',min_value=0.,value=2.3,key=f'ps_{seq}')
    end=b.number_input('End Cut MT',min_value=0.,value=.4,key=f'es_{seq}')
    scrap_rate=c.number_input('Scrap Rate/MT',min_value=0.,value=38000.,key=f'srt_{seq}')
    section('Manpower')
    names=[d.name for d in desigs];wages={d.name:d.min_wage_per_day for d in desigs}
    selected=st.multiselect('Workers',names,default=names[:2],key=f'sd_{seq}')
    worker_inputs={}
    for name in selected:
        a,b=st.columns(2)
        worker_inputs[name]=(a.number_input(f'{name} Count',min_value=0,value=2,key=f'hc_{seq}_{name}'),b.number_input(f'{name} Wage',min_value=0.,value=float(wages[name]),key=f'wg_{seq}_{name}'))
    section('Machine operations')
    chosen=st.multiselect('Machines',prod,default=prod[:2],key=f'sm_{seq}')
    machine_inputs={}
    for name in chosen:
        a,b,c=st.columns([1,1,1.6])
        machine_inputs[name]=(a.number_input(f'{name} MT',min_value=0.,value=5.,key=f'mq_{seq}_{name}'),b.number_input(f'{name} Hrs',min_value=0.,value=8.,key=f'mh_{seq}_{name}'),c.text_input(f'{name} Remark',value='',key=f'mr_{seq}_{name}'))
    section('Consumables')
    rates={c.name:c.admin_rate for c in cons}
    chosen_cons=st.multiselect('Consumables',list(rates),key=f'sc_{seq}')
    cons_inputs={name:(st.number_input(f'{name} Qty',min_value=0.,value=1.,key=f'cq_{seq}_{name}'),float(rates[name])) for name in chosen_cons}
    section('Power & utilities')
    a,b,c,d,e,f=st.columns(6)
    eb=a.number_input('EB',min_value=0.,value=624.8,key=f'ebu_{seq}')
    solar=b.number_input('SOLAR',min_value=0.,value=179.87,key=f'solu_{seq}')
    shed=c.number_input('SHED',min_value=0.,value=644.7,key=f'shedu_{seq}')
    ho=d.number_input('HO',min_value=0.,value=123.97,key=f'hou_{seq}')
    export=e.number_input('EXPORT',min_value=0.,value=36.,key=f'expu_{seq}')
    eb_amt=f.number_input('EB ₹',min_value=0.,value=5310.8,key=f'eba_{seq}')
    section('Hydra & maintenance')
    a,b,c=st.columns(3)
    hyd_hrs=a.number_input('Hydra Hrs',min_value=0.,value=3.5,key=f'hh_{seq}')
    hyd_mtr=b.number_input('Hydra Meter',min_value=0.,value=5993.3,key=f'hm_{seq}')
    hyd_dsl=c.number_input('Hydra Diesel ₹',min_value=0.,value=1800.,key=f'hd_{seq}')
    mm_sel=st.multiselect('Machine Maintenance',prod,key=f'mms_{seq}')
    mm_total=0.;notes=[]
    for name in mm_sel:
        a,b,c,d=st.columns([1,1.2,1.2,.9])
        cost=a.number_input(f'{name} ₹',min_value=0.,value=0.,key=f'mmc_{seq}_{name}')
        crew=b.text_input(f'{name} Crew',value='',key=f'mmp_{seq}_{name}')
        tools=c.text_input(f'{name} Tools',value='',key=f'mmt_{seq}_{name}')
        hours=d.number_input(f'{name} Hrs',min_value=0.,value=0.,key=f'mmh_{seq}_{name}')
        mm_total+=cost;notes.append(f'{name}[₹{cost},{hours}h,{crew},{tools}]')
    mv_sel=st.multiselect('Vehicle Maintenance',vehicles,key=f'mvs_{seq}')
    mv_total=sum(st.number_input(f'{v} ₹',min_value=0.,value=0.,key=f'mvc_{seq}_{v}') for v in mv_sel)
    st.caption(f'Vehicle Maintenance Cost: {fmt_inr_int(mv_total)}')
    workers_cost=sum(n*w for n,w in worker_inputs.values());cons_cost=sum(q*r for q,r in cons_inputs.values())
    preview=max(rm_mt*rm_rate+workers_cost+cons_cost+eb_amt+hyd_dsl+mm_total+mv_total-(peeled+end)*scrap_rate,0.)
    section('Review & save')
    a,b,c=st.columns(3)
    a.metric('Estimated production cost',fmt_inr_compact(preview))
    b.metric('Estimated unit cost / MT',fmt_inr_int(preview/fin_mt if fin_mt else 0.))
    c.metric('Balance to dispatch',f'{balance:.2f} MT')
    if st.button('Save Report',type='primary',key=f'save_rep_{seq}',use_container_width=True):
        hdr=DailyReportHeader(report_date=rep_date,rm_grade_size=black,bright_bar_size=bright,rm_issued_mt=rm_mt,rm_rate_per_mt=rm_rate,finished_qty_mt=fin_mt,eb_units=eb,solar_units=solar,d4_shed_units=shed,ho_units=ho,export_to_eb_units=export,eb_amount_per_day=eb_amt,hydra_hours=hyd_hrs,hydra_meter_reading=hyd_mtr,hydra_diesel_cost=hyd_dsl,maintenance_cost=mm_total+mv_total,maintenance_notes=' | '.join(notes),peeled_scrap_mt=peeled,end_cut_scrap_mt=end,scrap_rate_per_mt=scrap_rate,sales_value=disp_mt*sell_rate)
        db.add(hdr);db.flush()
        for name,(n,w) in worker_inputs.items():db.add(DailyWorkerEntry(report_id=hdr.id,designation=name,headcount=int(n),wage_per_day=w))
        for name,(q,h,remark) in machine_inputs.items():db.add(DailyMachineEntry(report_id=hdr.id,machine_name=name,qty_mt=q,running_hours=h,remark=remark))
        for name,(q,r) in cons_inputs.items():
            if q>0:db.add(DailyConsumableEntry(report_id=hdr.id,consumable_name=name,qty=q,rate=r))
        db.add(DailyStockDispatchEntry(report_id=hdr.id,section='DISPATCH',process_name=proc,customer_name=cust,dispatch_on_date=disp_mt))
        code=generate_unique_batch_code(db)
        db.add(DispatchBalanceBatch(batch_code=code,report_id=hdr.id,customer_name=cust,process_name=proc,bright_bar_size=bright,produced_mt=fin_mt,dispatched_mt=disp_mt,unit_cost_per_mt=preview/fin_mt if fin_mt>0 else 0.,selling_rate_per_mt=sell_rate,status='CLOSED' if balance<=.0001 else 'OPEN'))
        db.commit();st.session_state.entry_lot_seq+=1;st.success(f'Saved #{code} ({cust})');st.rerun()
    same=[r for r in db.query(DailyReportHeader).filter_by(report_date=rep_date).order_by(DailyReportHeader.id.desc()).all() if r is not None]
    if same:section('Saved reports for selected date');show_table(pd.DataFrame([x for x in (compute_report_pnl(r) for r in same) if x]))


init_db()
ensure_sqlite_columns()
db=SessionLocal()
seed_masters(db)
# Sample transactions are deliberately NOT inserted automatically.
if 'auth_user' not in st.session_state:st.session_state.auth_user=None
if 'entry_lot_seq' not in st.session_state:st.session_state.entry_lot_seq=1
if 'nav_page' not in st.session_state:st.session_state.nav_page='Overview'

if not st.session_state.auth_user:
    image_path=Path(__file__).resolve().parent/'brightbar_workers.png'
    photo_uri='data:image/png;base64,'+base64.b64encode(image_path.read_bytes()).decode('ascii') if image_path.is_file() else ''
    with st.container(key='bti_login_shell'):
        left,right=st.columns([.95,1.05],gap='medium')
        with left:
            with st.container(key='bti_login_form'):
                st.markdown('<div class="bt-login-overline">BRIGHT TECH INDUSTRIAL ERP</div><div class="bt-login-title">Welcome back!</div><div class="bt-login-sub">Sign in to manage steel bright bar production, dispatch, cost and operations.</div>',unsafe_allow_html=True)
                uid=st.text_input('User ID',placeholder='Enter your User ID',key='login_uid')
                pwd=st.text_input('Password',type='password',placeholder='Enter your Password',key='login_pwd')
                if st.button('SIGN IN →',type='primary',use_container_width=True,key='login_btn'):
                    acc=db.query(AppUser).filter_by(username=uid.strip(),is_active=True).first()
                    if acc and verify_password(pwd,acc.password_hash):
                        st.session_state.auth_user={'username':acc.username,'role':acc.role};st.rerun()
                    else:st.error('Invalid credentials or inactive account.')
                st.markdown('<div class="bt-login-foot">Secure ERP Access<br>Bright Tech Industrials India Pvt Ltd<br>Perundurai, Tamil Nadu<br>brighttech.net.in</div>',unsafe_allow_html=True)
        with right:
            # No indentation before the first HTML tag: Streamlit will render HTML rather than a code block.
            photo=f'<img class="bt-steel-photo" src="{photo_uri}" alt="Steel bright bar production">' if photo_uri else ''
            st.markdown(f'<div class="bt-steel">{photo}<div class="bt-steel-shine"></div><div class="bt-steel-logo"><img src="{LOGO}" alt="Bright Tech"></div><div class="bt-steel-copy"><strong>BRIGHT TECH<br>INDUSTRIALS INDIA PVT LTD</strong><p>Precision Steel Bright Bars<br>Production &amp; Dispatch Management</p><span class="bt-pill">STEEL • PRECISION • EXCELLENCE</span></div></div>',unsafe_allow_html=True)
    db.close();st.stop()

role=st.session_state.auth_user['role'];username=st.session_state.auth_user['username']
menu=['Overview','Delivery & Settlement','Machine Summary','Admin Masters'] if role=='admin' else ['Overview','Daily Entry','Delivery & Settlement','Machine Summary']
if st.session_state.nav_page not in menu:st.session_state.nav_page=menu[0]
with st.sidebar:
    st.markdown('### 🏭 BRIGHT TECH')
    st.caption('INDUSTRIAL ERP V2')
    st.caption(f'{username} · {role.upper()}')
    picked=st.radio('Navigation',menu,index=menu.index(st.session_state.nav_page))
    if picked!=st.session_state.nav_page:st.session_state.nav_page=picked;st.rerun()
    st.divider()
    if st.button('Logout',use_container_width=True):st.session_state.auth_user=None;st.rerun()
st.markdown(f'<div class="bt-header"><div><strong>BRIGHT TECH · {html.escape(st.session_state.nav_page)}</strong><br><small>Industrial ERP V2 | Steel Bright Bar Operations</small></div><span class="bt-pill">● LIVE</span></div>',unsafe_allow_html=True)
page=st.session_state.nav_page
if page=='Overview':render_overview(db)
elif page=='Delivery & Settlement':render_delivery_settlement(db)
elif page=='Machine Summary':render_machine_summary(db)
elif page=='Admin Masters':render_admin_masters(db)
elif page=='Daily Entry':render_daily_entry(db)
db.close()
