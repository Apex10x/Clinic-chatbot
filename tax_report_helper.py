import io
import calendar
import csv
from datetime import datetime
import streamlit as st
from fpdf import FPDF

def _safe_float(val):
    try:
        s = str(val).replace("$", "").replace(",", "").strip()
        return float(s) if s else 0.0
    except Exception:
        return 0.0

def render_eom_tax_report(shop_id: str, shop_data: dict, bookings_list: list, billing_ledger=None, save_shop_fn=None, all_shops_dict=None):
    st.markdown("---")
    st.markdown("### Profit & Tax Ledger")

    clinic_name = shop_data.get("name", f"Clinic #{shop_id}")
    now_dt = datetime.now()
    cur_ymd = now_dt.strftime("%Y-%m-%d")
    cur_ym = now_dt.strftime("%Y-%m")
    cur_yr = now_dt.strftime("%Y")

    presets = shop_data.setdefault("treatment_presets", [
        {
            "treatment": "Single Tooth Implant",
            "equipment": "Titanium Implant Kit + Sterile Pack",
            "equip_base": 320.0,
            "equip_tax": 25.0,
            "equip_sell": 600.0,
            "service_fee": 1900.0,
            "service_tax_pct": 0.0,
        },
        {
            "treatment": "Porcelain Veneer (Per Tooth)",
            "equipment": "Porcelain Lab + Bonding Kit",
            "equip_base": 400.0,
            "equip_tax": 30.0,
            "equip_sell": 650.0,
            "service_fee": 850.0,
            "service_tax_pct": 0.0,
        },
        {
            "treatment": "Botox / Filler Session",
            "equipment": "Botox Vial + Cannula Pack",
            "equip_base": 200.0,
            "equip_tax": 15.0,
            "equip_sell": 450.0,
            "service_fee": 400.0,
            "service_tax_pct": 0.0,
        },
    ])

    with st.expander("Service & Supply Rates", expanded=False):
        r_a1, r_a2, r_a3, r_a4 = st.columns([1.4, 1.4, 0.8, 0.8])
        with r_a1:
            n_tr = st.text_input("Service / Treatment Name", placeholder="e.g., Zirconia Crown", key=f"pr_tr_{shop_id}")
        with r_a2:
            n_eq = st.text_input("Equipment Name", placeholder="e.g., Lab + Cement Kit", key=f"pr_eq_{shop_id}")
        with r_a3:
            n_eb = st.number_input("Equip Cost ($)", min_value=0.0, max_value=50000.0, value=250.0, step=10.0, key=f"pr_eb_{shop_id}")
        with r_a4:
            n_et = st.number_input("Equip Tax ($)", min_value=0.0, max_value=10000.0, value=15.0, step=1.0, key=f"pr_et_{shop_id}")

        r_b1, r_b2, r_b3, r_b4 = st.columns([1.0, 1.0, 0.9, 0.9])
        with r_b1:
            n_es = st.number_input("Equip Billed to Patient ($)", min_value=0.0, max_value=50000.0, value=450.0, step=10.0, key=f"pr_es_{shop_id}")
        with r_b2:
            n_sf = st.number_input("Doctor Service Charge ($)", min_value=0.0, max_value=100000.0, value=850.0, step=25.0, key=f"pr_sf_{shop_id}")
        with r_b3:
            n_stx = st.number_input("Service Tax (%)", min_value=0.0, max_value=50.0, value=0.0, step=0.25, key=f"pr_stx_{shop_id}")
        with r_b4:
            st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
            if st.button("Save Rate", key=f"pr_add_{shop_id}", use_container_width=True):
                if n_tr.strip():
                    presets.append({
                        "treatment": n_tr.strip(),
                        "equipment": n_eq.strip() or "Clinical Supply",
                        "equip_base": float(n_eb),
                        "equip_tax": float(n_et),
                        "equip_sell": float(n_es),
                        "service_fee": float(n_sf),
                        "service_tax_pct": float(n_stx),
                    })
                    if save_shop_fn and all_shops_dict is not None:
                        save_shop_fn(all_shops_dict)
                    st.success(f"✦ Added {n_tr.strip()}")

        for idx_p, pr in enumerate(presets):
            c_l1, c_l2, c_l3 = st.columns([2.1, 1.7, 0.4])
            _eq_tot_c = float(pr.get("equip_base", 0.0)) + float(pr.get("equip_tax", 0.0))
            _eq_pr_p = float(pr.get("equip_sell", _eq_tot_c)) - _eq_tot_c
            c_l1.write(f"**{pr.get('treatment')}** | Equip: `{pr.get('equipment')}` (Cost+Tax `${_eq_tot_c:,.2f}` → Sold `${float(pr.get('equip_sell', 0)):,.2f}` | Equip Profit `${_eq_pr_p:,.2f}`)")
            c_l2.caption(f"Service Charge: `${float(pr.get('service_fee', 0)):,.2f}` + Tax `{float(pr.get('service_tax_pct', 0)):.2f}%`")
            if c_l3.button("✕", key=f"prd_{shop_id}_{idx_p}"):
                presets.pop(idx_p)
                if save_shop_fn and all_shops_dict is not None:
                    save_shop_fn(all_shops_dict)
                st.rerun()
    patient_ledger = shop_data.setdefault("patient_profit_ledger", [])
    with st.expander("Patient Billing", expanded=True):
        preset_names = [p["treatment"] for p in presets] + ["Custom Service / Treatment"]
        q1, q2, q3 = st.columns([1.2, 1.4, 0.8])
        with q1:
            pb_patient = st.text_input("Patient Name", placeholder="Sarah Jenkins", key=f"pb_pt_{shop_id}")
        with q2:
            sel_preset = st.selectbox("procedure", options=preset_names, key=f"pb_prsel_{shop_id}")
        with q3:
            pb_status = st.selectbox("Status", ["PAID", "PENDING"], key=f"pb_st_{shop_id}")

        matched_p = next((p for p in presets if p["treatment"] == sel_preset), None)
        def_eb = float(matched_p.get("equip_base", 50.0)) if matched_p else 50.0
        def_et = float(matched_p.get("equip_tax", 0.0)) if matched_p else 0.0
        def_es = float(matched_p.get("equip_sell", 100.0)) if matched_p else 100.0
        def_sf = float(matched_p.get("service_fee", 400.0)) if matched_p else 400.0
        def_stx = float(matched_p.get("service_tax_pct", 0.0)) if matched_p else 0.0
        def_eq_txt = str(matched_p.get("equipment", "Clinical Supply")) if matched_p else "Clinical Supply"

        q4, q5, q6, q7 = st.columns(4)
        with q4:
            pb_equip = st.text_input("Clinical supply", value=def_eq_txt, key=f"pb_eq_{shop_id}_{sel_preset}")
        with q5:
            pb_eq_base = st.number_input("Suppy Cost ($)", min_value=0.0, value=def_eb, step=10.0, key=f"pb_eb_{shop_id}_{sel_preset}")
        with q6:
            pb_eq_tax = st.number_input("Supply Tax ($)", min_value=0.0, value=def_et, step=5.0, key=f"pb_et_{shop_id}_{sel_preset}")
        with q7:
            pb_eq_sell = st.number_input("Supply Billed ($)", min_value=0.0, value=def_es, step=10.0, key=f"pb_es_{shop_id}_{sel_preset}")

        q8, q9, q10 = st.columns([1.2, 1.0, 1.2])
        with q8:
            pb_srv_fee = st.number_input("Provider Fee ($)", min_value=0.0, value=def_sf, step=25.0, key=f"pb_sf_{shop_id}_{sel_preset}")
        with q9:
            pb_srv_tax_pct = st.number_input("Sales Tax (%)", min_value=0.0, max_value=50.0, value=def_stx, step=0.5, key=f"pb_stx_{shop_id}_{sel_preset}")
        with q10:
            pb_date = st.date_input("Visit Date", value=datetime.now().date(), key=f"pb_dt_{shop_id}")

        eq_total_cost = round(pb_eq_base + pb_eq_tax, 2)
        eq_net_profit = round(pb_eq_sell - eq_total_cost, 2)
        srv_tax_amt = round(pb_srv_fee * (pb_srv_tax_pct / 100.0), 2)
        patient_grand_total = round(pb_eq_sell + pb_srv_fee + srv_tax_amt, 2)
        clinic_net_profit = round(eq_net_profit + pb_srv_fee, 2)

        st.markdown(f"""
    <div style="background:#FAFAFA;border:1px solid #E4E4E7;border-radius:12px;padding:16px 18px;margin:14px 0;">
        <div style="display:flex;justify-content:space-between;margin-bottom:8px;font-size:14px;color:#52525B;">
            <span>Total Billed</span>
            <strong style="color:#09090B;">${patient_grand_total:,.2f}</strong>
        </div>
        <div style="display:flex;justify-content:space-between;margin-bottom:8px;font-size:14px;color:#52525B;">
            <span>Supply Cost &bull; Margin</span>
            <span style="color:#18181B;">${eq_total_cost:,.2f} &bull; <strong>${eq_net_profit:,.2f}</strong></span>
        </div>
        <div style="display:flex;justify-content:space-between;margin-bottom:10px;font-size:14px;color:#52525B;">
            <span>Provider Fee &bull; Sales Tax</span>
            <span style="color:#18181B;">${pb_srv_fee:,.2f} &bull; ${srv_tax_amt:,.2f}</span>
        </div>
        <div style="border-top:1px solid #E4E4E7;padding-top:10px;display:flex;justify-content:space-between;font-size:16px;">
            <span style="font-weight:600;color:#09090B;">Net Profit</span>
            <strong style="color:#09090B;">${clinic_net_profit:,.2f}</strong>
        </div>
    </div>
    """, unsafe_allow_html=True)
        

        if st.button("Save to Ledger", key=f"pb_add_{shop_id}", use_container_width=True):
            if pb_patient.strip():
                patient_ledger.append({
                    "date": str(pb_date),
                    "patient": pb_patient.strip(),
                    "treatment": sel_preset,
                    "equipment": pb_equip.strip(),
                    "equip_base": round(pb_eq_base, 2),
                    "equip_tax": round(pb_eq_tax, 2),
                    "equip_total_cost": eq_total_cost,
                    "equip_billed": round(pb_eq_sell, 2),
                    "equip_profit": eq_net_profit,
                    "service_charge": round(pb_srv_fee, 2),
                    "service_tax": srv_tax_amt,
                    "patient_total": patient_grand_total,
                    "net_profit": clinic_net_profit,
                    "status": pb_status,
                })
                if save_shop_fn and all_shops_dict is not None:
                    save_shop_fn(all_shops_dict)
                elif all_shops_dict is not None:
                    import json as _js_l
                    with open("shops.json", "w", encoding="utf-8") as _fl:
                        _js_l.dump(all_shops_dict, _fl, indent=2)
                st.success(f"✦ Recorded {pb_patient.strip()} — Equip Profit: `${eq_net_profit:,.2f}` | Total Net Profit: `${clinic_net_profit:,.2f}`")
                st.rerun()

    st.markdown("---")
    f1, f2, f3 = st.columns([1.1, 1.1, 1.1])
    with f1:
        period_mode = st.selectbox("Report Period", ["Single Month", "Full Year", "All-Time Ledger"], key=f"cpa_pmode_{shop_id}")
    now_dt = datetime.now()
    years_list = list(range(2024, now_dt.year + 2))
    with f2:
        sel_yr = st.selectbox("Year", options=years_list, index=years_list.index(now_dt.year), key=f"cpa_yr_{shop_id}", disabled=(period_mode == "All-Time Ledger"))
    with f3:
        sel_mo = st.selectbox("Month", options=list(range(1, 13)), index=now_dt.month - 1, format_func=lambda m: calendar.month_name[m], key=f"cpa_mo_{shop_id}", disabled=(period_mode != "Single Month"))
    
    if period_mode == "Single Month":
        prefix = f"{sel_yr}-{sel_mo:02d}"
        period_label = f"{calendar.month_name[sel_mo]} {sel_yr}"
    elif period_mode == "Full Year":
        prefix = f"{sel_yr}-"
        period_label = f"Full Year {sel_yr}"
    else:
        prefix = ""
        period_label = "All-Time Complete Ledger"
    
    filtered_entries = [e for e in patient_ledger if str(e.get("date", "")).startswith(prefix)]
    
    tot_billed = sum(float(e.get("patient_total", 0.0)) for e in filtered_entries)
    tot_eq_cost = sum(float(e.get("equip_total_cost", 0.0)) for e in filtered_entries)
    tot_eq_profit = sum(float(e.get("equip_profit", 0.0)) for e in filtered_entries)
    tot_srv_charge = sum(float(e.get("service_charge", 0.0)) for e in filtered_entries)
    tot_srv_tax = sum(float(e.get("service_tax", 0.0)) for e in filtered_entries)
    tot_net_profit = sum(float(e.get("net_profit", 0.0)) for e in filtered_entries)
    
    k1, k2, k3 = st.columns(3)
    k1.metric("1. Total Patient Billed", f"${tot_billed:,.2f}")
    k2.metric("2. Total Saman Cost + Tax", f"${tot_eq_cost:,.2f}")
    k3.metric("3. Saman Net Profit", f"${tot_eq_profit:,.2f}")
    
    k4, k5, k6 = st.columns(3)
    k4.metric("4. Doctor Service Charges", f"${tot_srv_charge:,.2f}")
    k5.metric("5. Service Tax Collected", f"${tot_srv_tax:,.2f}")
    k6.metric("6. Total Clinic Net Profit", f"${tot_net_profit:,.2f}")
    
    if filtered_entries:
        st.dataframe(filtered_entries, use_container_width=True)
    else:
        st.caption(f"No itemized patient bills recorded yet for {period_label}.")
    
    c_dl1, c_dl2 = st.columns(2)
    with c_dl1:
        csv_buf = io.StringIO()
        writer = csv.writer(csv_buf)
        writer.writerow(["Date", "Patient", "Treatment", "Equipment", "Saman Base Cost ($)", "Saman Purchase Tax ($)", "Total Saman Cost+Tax ($)", "Saman Billed ($)", "Saman Profit ($)", "Doctor Service Charge ($)", "Service Tax ($)", "Total Patient Bill ($)", "Total Clinic Net Profit ($)", "Status"])
        for e in filtered_entries:
            writer.writerow([
                e.get("date", ""), e.get("patient", ""), e.get("treatment", ""), e.get("equipment", ""),
                e.get("equip_base", 0), e.get("equip_tax", 0), e.get("equip_total_cost", 0),
                e.get("equip_billed", 0), e.get("equip_profit", 0), e.get("service_charge", 0),
                e.get("service_tax", 0), e.get("patient_total", 0), e.get("net_profit", 0), e.get("status", "PAID")
            ])
        st.download_button(
            label=f"✦ Download Split Excel / CSV ({period_label})",
            data=csv_buf.getvalue().encode("utf-8"),
            file_name=f"{clinic_name.replace(' ', '_')}_CPA_Ledger_{period_label.replace(' ', '_')}.csv",
            mime="text/csv",
            key=f"dl_csv_{shop_id}",
            use_container_width=True,
        )
    
    with c_dl2:
        try:
            from fpdf import FPDF
            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Helvetica", "B", 15)
            pdf.cell(0, 10, f"{clinic_name} - CPA Split Profit & Tax Ledger", ln=True)
            pdf.set_font("Helvetica", "", 10)
            pdf.cell(0, 7, f"Period: {period_label} | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", ln=True)
            pdf.ln(3)
            pdf.set_font("Helvetica", "B", 10)
            pdf.cell(0, 7, f"Total Patient Billed: ${tot_billed:,.2f} | Total Saman Cost+Tax: ${tot_eq_cost:,.2f} | Saman Profit: ${tot_eq_profit:,.2f}", ln=True)
            pdf.cell(0, 7, f"Doctor Service Fees: ${tot_srv_charge:,.2f} | Service Tax: ${tot_srv_tax:,.2f} | Total Net Profit: ${tot_net_profit:,.2f}", ln=True)
            pdf.ln(4)
            pdf.set_font("Helvetica", "", 8)
            for e in filtered_entries:
                line = f"{e.get('date','')} | {e.get('patient','')} | {e.get('treatment','')} | SamanCost: ${float(e.get('equip_total_cost',0)):,.2f} | SamanProfit: ${float(e.get('equip_profit',0)):,.2f} | SrvFee: ${float(e.get('service_charge',0)):,.2f} | Tax: ${float(e.get('service_tax',0)):,.2f} | Net: ${float(e.get('net_profit',0)):,.2f}"
                pdf.cell(0, 6, line[:125], ln=True)
            pdf_bytes = bytes(pdf.output())
            st.download_button(
                label=f"✦ Download Official CPA Tax PDF ({period_label})",
                data=pdf_bytes,
                file_name=f"{clinic_name.replace(' ', '_')}_CPA_Tax_Report_{period_label.replace(' ', '_')}.pdf",
                mime="application/pdf",
                key=f"dl_pdf_{shop_id}",
                use_container_width=True,
            )
        except Exception as _pdf_err:
            st.caption(f"PDF generator note: {_pdf_err}")
            
