import streamlit as st
import requests
import json

st.title('Financial Digital Twin Dashboard')

jwt_token = st.text_input('JWT Token', type='password')
api_base = st.text_input('API Base URL', value='http://127.0.0.1:8000/api/v1')

if not jwt_token:
    st.warning('Please enter a JWT token to authenticate API calls.')
else:
    headers = {'Authorization': f'Bearer {jwt_token}'}
    
    if st.button('Health Check'):
        try:
            r = requests.get(f"{api_base}/health", headers=headers)
            st.json(r.json())
        except Exception as e:
            st.error(f'Error: {e}')
    
    twin_id = st.text_input('Twin ID')
    if twin_id:
        if st.button('Get Twin State'):
            try:
                r = requests.get(f"{api_base}/twin/{twin_id}", headers=headers)
                st.json(r.json())
            except Exception as e:
                st.error(f'Error: {e}')
        if st.button('30‑Day Forecast'):
            try:
                r = requests.get(f"{api_base}/twin/{twin_id}/forecast", headers=headers)
                st.json(r.json())
            except Exception as e:
                st.error(f'Error: {e}')
        if st.button('Run RL Action'):
            payload = {"days_to_next_fixed_debit": 5, "fixed_debit_amount_due": 0.0}
            try:
                r = requests.post(f"{api_base}/twin/{twin_id}/rl-action", headers={**headers, 'Content-Type': 'application/json'}, json=payload)
                st.json(r.json())
            except Exception as e:
                st.error(f'Error: {e}')
        if st.button('Two‑Pot Simulation'):
            # Example parameters – you can adjust as needed
            params = {
                'vested_balance': 100000,
                'monthly_contribution': 5000,
                'months_elapsed': 6,
                'withdrawal': 0,
                'baseline_income': 180000,
                'arrears': 0,
            }
            try:
                r = requests.get(f"{api_base}/statutory/two-pot", headers=headers, params=params)
                st.json(r.json())
            except Exception as e:
                st.error(f'Error: {e}')
        if st.button('Evaluate Sweep (Guardrail)'):
            sweep_payload = {
                "sweep_amount": 2000,
                "post_sweep_balance": 5000,
                "minimum_liquid_buffer": 3000,
                "requires_2fa": False,
                "current_balance": 7000,
            }
            try:
                r = requests.post(f"{api_base}/guardrail/evaluate-sweep", headers={**headers, 'Content-Type': 'application/json'}, json=sweep_payload)
                st.json(r.json())
            except Exception as e:
                st.error(f'Error: {e}')
