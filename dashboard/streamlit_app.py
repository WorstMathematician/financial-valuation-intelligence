"""Optional Streamlit frontend; install requirements-dashboard.txt."""
from pathlib import Path
import sys
import pandas as pd
import streamlit as st
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'src'))
from model import npv,irr
O=ROOT/'outputs'; st.set_page_config(page_title='Valuation Intelligence',layout='wide'); st.title('Financial Valuation Intelligence'); st.caption('FY2026 research snapshot; not a trading signal.')
if not (O/'enterprise_scenarios.csv').exists(): st.error('Run python src/build.py first'); st.stop()
options={'Enterprise DCF':'enterprise_scenarios','Forecast evaluation':'ml_metrics','Peer multiples':'peer_multiples','Portfolio allocation':'portfolio_allocations'}
name=st.selectbox('Research view',list(options)); st.dataframe(pd.read_csv(O/f'{options[name]}.csv'),use_container_width=True)
st.line_chart(pd.read_csv(O/'history_extended.csv').set_index('year').fcf_m/1000); st.caption('Historical cash FCF, USD billions')
st.subheader('Capital budgeting'); i=st.number_input('Initial investment ($M)',min_value=1.,value=51397.); c=st.number_input('Annual cash flow ($M)',min_value=0.,value=8365.); r=st.slider('Discount rate',0.,.3,.1); n=st.slider('Life (years)',1,50,10); flows=[-i]+[c]*n
try: rate=f'{irr(flows):.2%}'
except ValueError: rate='Undefined'
a,b=st.columns(2); a.metric('NPV ($M)',f'{npv(r,flows):,.2f}'); b.metric('IRR',rate)
