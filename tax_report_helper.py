import io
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
    st.markdown("### ✦ Per-Equipment Profit, Service Charge & Tax Report (100% Custom Rates)")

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

    with st.expander("✦ Clinic Equipment & Service Rate Card (Set Cost, Taxes & Selling Rates)", expanded=False):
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
            if st.button("✦ Save Preset", key=f"pr_add_{shop_id}", use_container_width=True):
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
    with st.expander("✦ 3-Second Per-Patient Bill (Equipment Profit + Service Charge & Tax)", expanded=True):
        preset_names = [p["treatment"] for p in presets] + ["Custom Service / Treatment"]
        q1, q2, q3 = st.columns([1.2, 1.4, 0.8])
        with q1:
            pb_patient = st.text_input("Patient Name", placeholder="Sarah Jenkins", key=f"pb_pt_{shop_id}")
        with q2:
            sel_preset = st.selectbox("Select Treatment / Service", options=preset_names, key=f"pb_prsel_{shop_id}")
        with q3:
            pb_status = st.selectbox("Status", ["PAID", "PENDING"], key=f"pb_st_{shop_id}")

        matched_p = next((p for p in presets if p["treatment"] == sel_preset), None)
        def_eb = float(matched_p.get("equip_base", 50.0)) if matched_p else 50.0
        def_et = float(matched_p.get("equip_tax", 0.0)) if matched_p else 0.0
        def_es = float(matched_p.get("equip_sell", 100.0)) if matched_p else 100.0
        def_sf = float(matched_p.get("service_fee", 400.0)) if matched_p else 400.0
        def_stx = float(matched_p.get("service_tax_pct", 0.0)) if matched_p else 0.0
        def_eq_txt = str(matched_p.get("equipment", "Clinical Supply")) if matched_p else "Clinical Supply"

        st.markdown("**A. Equipment Cost, Purchase Tax & Equipment Profit**")
        e1, e2, e3, e4 = st.columns([1.2, 0.9, 0.9, 1.0])
        with e1:
            pb_eq_note = st.text_input("Equipment Used", value=def_eq_txt, key=f"pb_eqn_{shop_id}_{sel_preset}")
        with e2:
            pb_ebase = st.number_input("Equip Cost ($)", min_value=0.0, max_value=50000.0, value=def_eb, step=5.0, key=f"pb_eb_{shop_id}_{sel_preset}")
        with e3:
            pb_etax = st.number_input("Equip Tax ($)", min_value=0.0, max_value=10000.0, value=def_et, step=1.0, key=f"pb_et_{shop_id}_{sel_preset}")
        with e4:
            pb_esell = st.number_input("Equip Billed ($)", min_value=0.0, max_value=50000.0, value=def_es, step=10.0, key=f"pb_es_{shop_id}_{sel_preset}")

        st.markdown("**B. Doctor Service Charge & Service Tax**")
        s1, s2 = st.columns(2)
        with s1:
            pb_sfee = st.number_input("Doctor Service Charge ($)", min_value=0.0, max_value=100000.0, value=def_sf, step=25.0, key=f"pb_sf_{shop_id}_{sel_preset}")
        with s2:
            pb_stax_pct = st.number_input("Service Tax (%)", min_value=0.0, max_value=50.0, value=def_stx, step=0.25, key=f"pb_stx_{shop_id}_{sel_preset}")

        tot_eq_cost = round(float(pb_ebase) + float(pb_etax), 2)
        eq_profit = round(float(pb_esell) - tot_eq_cost, 2)
        srv_tax_amt = round(float(pb_sfee) * (float(pb_stax_pct) / 100.0), 2)
        tot_srv_bill = round(float(pb_sfee) + srv_tax_amt, 2)
        grand_patient_bill = round(float(pb_esell) + tot_srv_bill, 2)
        total_doctor_profit = round(eq_profit + float(pb_sfee), 2)
        net_margin_pct = round((total_doctor_profit / (float(pb_esell) + float(pb_sfee)) * 100.0), 1) if (pb_esell + pb_sfee) > 0 else 0.0

        st.info(
            f"✦ **1) Equipment:** Billed `${pb_esell:,.2f}` − (Cost `${pb_ebase:,.2f}` + Tax `${pb_etax:,.2f}`) = **Equip Profit: `${eq_profit:,.2f}`**\n\n"
            f"✦ **2) Service:** Charge `${pb_sfee:,.2f}` + Tax ({pb_stax_pct:.2f}%) `${srv_tax_amt:,.2f}` = **Service Total: `${tot_srv_bill:,.2f}`**\n\n"
            f"✦ **3) Final Summary:** Total Patient Bill: **`${grand_patient_bill:,.2f}`**  |  **Total Doctor Net Profit: `${total_doctor_profit:,.2f}` ({net_margin_pct:.1f}% Margin)**"
        )

        if st.button("✦  1-Click Generate Bill & Save Split Profit", key=f"pb_save_{shop_id}", use_container_width=True):
            if pb_patient.strip():
                patient_ledger.append({
                    "date": cur_ymd,
                    "patient": pb_patient.strip(),
                    "service": sel_preset,
                    "equipment_used": pb_eq_note.strip() or "Clinical Supply",
                    "equip_base": round(float(pb_ebase), 2),
                    "equip_tax": round(float(pb_etax), 2),
                    "equip_cost": tot_eq_cost,
                    "equip_sell": round(float(pb_esell), 2),
                    "equip_profit": eq_profit,
                    "service_fee": round(float(pb_sfee), 2),
                    "service_tax_pct": round(float(pb_stax_pct), 3),
                    "service_tax_amt": srv_tax_amt,
                    "billed": grand_patient_bill,
                    "profit": total_doctor_profit,
                    "margin_pct": net_margin_pct,
                    "status": pb_status,
                })
                if save_shop_fn and all_shops_dict is not None:
                    save_shop_fn(all_shops_dict)
                st.success(f"✦ Saved {pb_patient.strip()} | Equip Profit: ${eq_profit:,.2f} + Service: ${pb_sfee:,.2f} = Net Profit: ${total_doctor_profit:,.2f}")
              months_set = {cur_ym}
    years_set = {cur_yr}
    for entry in patient_ledger:
        ed = str(entry.get("date", ""))
        if len(ed) >= 7 and ed[4] == "-":
            months_set.add(ed[:7])
            years_set.add(ed[:4])

    p_col1, p_col2 = st.columns([1.2, 1.5])
    with p_col1:
        period_type = st.selectbox("Report Period", ["Single Month", "Full Year", "All-Time (Start to Now)"], key=f"eom_ptype_{shop_id}")
    with p_col2:
        if period_type == "Single Month":
            sel_period = st.selectbox("Select Month (YYYY-MM)", sorted(months_set, reverse=True), key=f"eom_ym_{shop_id}")
        elif period_type == "Full Year":
            sel_period = st.selectbox("Select Year (YYYY)", sorted(years_set, reverse=True), key=f"eom_yr_{shop_id}")
        else:
            sel_period = "ALL-TIME"
            st.text_input("Selected Range", value="All Records (Start to Present)", disabled=True, key=f"eom_all_{shop_id}")

    def _matches(d_val: str) -> bool:
        return True if sel_period == "ALL-TIME" else str(d_val).startswith(sel_period)

    m_entries = [e for e in patient_ledger if _matches(e.get("date", ""))]
    sum_patient_billed = 0.0
    sum_equip_cost_tax = 0.0
    sum_equip_profit = 0.0
    sum_service_fee = 0.0
    sum_service_tax = 0.0
    sum_net_profit = 0.0
    pending_amt = 0.0
    rows = []

    for e in m_entries:
        b_tot = _safe_float(e.get("billed", 0))
        eq_c = _safe_float(e.get("equip_cost", 0))
        eq_s = _safe_float(e.get("equip_sell", eq_c))
        eq_p = _safe_float(e.get("equip_profit", round(eq_s - eq_c, 2)))
        s_fee = _safe_float(e.get("service_fee", round(b_tot - eq_s, 2)))
        s_tax = _safe_float(e.get("service_tax_amt", 0))
        tot_p = _safe_float(e.get("profit", round(eq_p + s_fee, 2)))
        st_txt = str(e.get("status", "PAID")).upper()
        if st_txt == "PAID":
            sum_patient_billed += b_tot
            sum_equip_cost_tax += eq_c
            sum_equip_profit += eq_p
            sum_service_fee += s_fee
            sum_service_tax += s_tax
            sum_net_profit += tot_p
        else:
            pending_amt += b_tot
        rows.append({
            "Date": str(e.get("date", sel_period)),
            "Patient": str(e.get("patient", "Patient")),
            "Service": str(e.get("service", "Treatment")),
            "Equipment": str(e.get("equipment_used", "-")),
            "EquipCost": eq_c,
            "EquipSell": eq_s,
            "EquipProfit": eq_p,
            "ServiceFee": s_fee,
            "ServiceTax": s_tax,
            "TotalBill": b_tot,
            "NetProfit": tot_p,
            "Status": st_txt,
        })

    m1, m2, m3, m4, m5, m6 = st.columns(6)
    m1.metric("Total Billed", f"${sum_patient_billed:,.2f}")
    m2.metric("Equip Cost+Tax", f"${sum_equip_cost_tax:,.2f}")
    m3.metric("Equip Profit", f"${sum_equip_profit:,.2f}")
    m4.metric("Service Revenue", f"${sum_service_fee:,.2f}")
    m5.metric("Service Tax", f"${sum_service_tax:,.2f}")
    m6.metric("Total Net Profit", f"${sum_net_profit:,.2f}", delta=f"${pending_amt:,.2f} Pending", delta_color="off")

    csv_buf = io.StringIO()
    writer = csv.writer(csv_buf)
    writer.writerow(["Clinic Name", clinic_name, "Period", sel_period])
    writer.writerow([
        "Total Collected ($)", f"{sum_patient_billed:.2f}",
        "Equip Cost+Tax ($)", f"{sum_equip_cost_tax:.2f}",
        "Equip Profit ($)", f"{sum_equip_profit:.2f}",
        "Service Fee ($)", f"{sum_service_fee:.2f}",
        "Service Tax ($)", f"{sum_service_tax:.2f}",
        "Total Doctor Net Profit ($)", f"{sum_net_profit:.2f}",
        "Pending ($)", f"{pending_amt:.2f}",
    ])
    writer.writerow([])
    writer.writerow(["Date", "Patient", "Treatment", "Equipment", "Equip Cost+Tax ($)", "Equip Billed ($)", "Equip Profit ($)", "Service Charge ($)", "Service Tax ($)", "Total Bill ($)", "Total Net Profit ($)", "Status"])
    for r in rows:
        writer.writerow([
            r["Date"], r["Patient"], r["Service"], r["Equipment"],
            f"{r['EquipCost']:.2f}", f"{r['EquipSell']:.2f}", f"{r['EquipProfit']:.2f}",
            f"{r['ServiceFee']:.2f}", f"{r['ServiceTax']:.2f}", f"{r['TotalBill']:.2f}",
            f"{r['NetProfit']:.2f}", r["Status"],
        ])
    csv_bytes = csv_buf.getvalue().encode("utf-8")

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_fill_color(15, 17, 22)
    pdf.rect(0, 0, 210, 34, "F")
    pdf.set_text_color(212, 175, 55)
    pdf.set_font("Helvetica", "B", 13)
    pdf.cell(0, 12, f"{clinic_name[:38]} - SPLIT EQUIPMENT & SERVICE PROFIT LEDGER", ln=True, align="C")
    pdf.set_text_color(235, 235, 235)
    pdf.set_font("Helvetica", "", 9)
    pdf.cell(0, 7, f"Period: {sel_period}  |  Generated: {cur_ymd}", ln=True, align="C")

    pdf.ln(14)
    pdf.set_text_color(20, 20, 20)
    pdf.set_font("Helvetica", "B", 8)
    pdf.cell(38, 10, f"Eq Cost: ${sum_equip_cost_tax:,.2f}", border=1, align="C")
    pdf.cell(38, 10, f"Eq Profit: ${sum_equip_profit:,.2f}", border=1, align="C")
    pdf.cell(38, 10, f"Srv Fee: ${sum_service_fee:,.2f}", border=1, align="C")
    pdf.cell(38, 10, f"Srv Tax: ${sum_service_tax:,.2f}", border=1, align="C")
    pdf.cell(38, 10, f"Net Profit: ${sum_net_profit:,.2f}", border=1, align="C")
    pdf.ln(14)

    pdf.set_fill_color(240, 240, 240)
    pdf.set_font("Helvetica", "B", 7.5)
    pdf.cell(20, 8, "Date", border=1, fill=True)
    pdf.cell(30, 8, "Patient", border=1, fill=True)
    pdf.cell(24, 8, "Eq Cost+Tax", border=1, fill=True, align="R")
    pdf.cell(24, 8, "Eq Profit", border=1, fill=True, align="R")
    pdf.cell(24, 8, "Srv Charge", border=1, fill=True, align="R")
    pdf.cell(22, 8, "Srv Tax", border=1, fill=True, align="R")
    pdf.cell(22, 8, "Total Bill", border=1, fill=True, align="R")
    pdf.cell(24, 8, "Net Profit", border=1, fill=True, align="R")
    pdf.ln()

    pdf.set_font("Helvetica", "", 7.5)
    if rows:
        for r in rows:
            pdf.cell(20, 8, r["Date"][:10], border=1)
            pdf.cell(30, 8, r["Patient"][:16], border=1)
            pdf.cell(24, 8, f"${r['EquipCost']:,.2f}", border=1, align="R")
            pdf.cell(24, 8, f"${r['EquipProfit']:,.2f}", border=1, align="R")
            pdf.cell(24, 8, f"${r['ServiceFee']:,.2f}", border=1, align="R")
            pdf.cell(22, 8, f"${r['ServiceTax']:,.2f}", border=1, align="R")
            pdf.cell(22, 8, f"${r['TotalBill']:,.2f}", border=1, align="R")
            pdf.cell(24, 8, f"${r['NetProfit']:,.2f}", border=1, align="R")
            pdf.ln()
    else:
        pdf.cell(190, 9, "No patient split equipment & service records logged for this period.", border=1, align="C")
        pdf.ln()

    raw_pdf = pdf.output(dest="S")
    pdf_bytes = raw_pdf.encode("latin-1") if isinstance(raw_pdf, str) else bytes(raw_pdf)

    d1, d2 = st.columns(2)
    with d1:
        st.download_button(
            "✦  Download Split Profit & Tax PDF",
            data=pdf_bytes,
            file_name=f"Split_Profit_Tax_Report_{sel_period}.pdf",
            mime="application/pdf",
            key=f"dl_eom_pdf_{shop_id}",
            use_container_width=True,
        )
    with d2:
        st.download_button(
            "✦  Download Split Excel / CSV Ledger",
            data=csv_bytes,
            file_name=f"Split_Profit_Tax_Ledger_{sel_period}.csv",
            mime="text/csv",
            key=f"dl_eom_csv_{shop_id}",
            use_container_width=True,
        )
      
