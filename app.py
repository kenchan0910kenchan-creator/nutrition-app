import streamlit as st
import pandas as pd
from datetime import date

st.title("栄養計算アプリ（Harris-Benedict）")

# ===== セッション初期化 =====
if "history" not in st.session_state:
    st.session_state.history = []

if "patients" not in st.session_state:
    st.session_state.patients = {}

# ===== 患者情報 =====
st.header("患者情報")

name = st.text_input("名前")
record_date = st.date_input("日付", value=date.today())

# ===== 呼び出し =====
selected_data = None
if st.session_state.patients:
    selected = st.selectbox("保存データ呼び出し", ["なし"] + list(st.session_state.patients.keys()))
    if selected != "なし":
        selected_data = st.session_state.patients[selected]
        st.success("保存データ読み込み済み")

# ===== 入力（keyで管理）=====
st.header("基本情報")

if selected_data:
    st.session_state.age = selected_data.get("年齢", 30)
    st.session_state.sex = selected_data.get("性別", "male")
    st.session_state.height = selected_data.get("身長", 170)
    st.session_state.weight = selected_data.get("体重", 65.0)

age = st.number_input("年齢", 0, 120, key="age")
sex = st.selectbox("性別", ["male", "female"], key="sex")
height = st.number_input("身長(cm)", 100, 220, key="height")
weight = st.number_input("体重(kg)", 30.0, 150.0, key="weight")

# ===== 係数 =====
st.header("係数")

stress_dict = {
    0.9: "0.9（低代謝）",
    1.0: "1.0（安静）",
    1.1: "1.1（軽度）",
    1.2: "1.2（発熱）",
    1.3: "1.3（軽度侵襲）",
    1.4: "1.4（中等度侵襲）",
    1.5: "1.5（手術後）",
    1.6: "1.6（感染）",
    1.7: "1.7（重度侵襲）",
    1.8: "1.8（重症）"
}

activity_dict = {
    1.0: "1.0（寝たきり）",
    1.1: "1.1（ほぼ安静）",
    1.2: "1.2（軽い活動）",
    1.3: "1.3（リハあり）",
    1.4: "1.4（中等度活動）",
    1.5: "1.5（歩行可）",
    1.6: "1.6（活発）",
    1.7: "1.7（高活動）"
}

stress = st.selectbox("ストレス係数", list(stress_dict.keys()), format_func=lambda x: stress_dict[x])
activity = st.selectbox("活動係数", list(activity_dict.keys()), format_func=lambda x: activity_dict[x])

# ===== 運動 =====
st.header("運動")

mets = st.selectbox("運動強度(METs)", [1.0, 2.0, 3.0, 4.0, 6.0])
time = st.number_input("運動時間(分)", 0, 180, 30)

# ===== タンパク質 =====
st.header("タンパク質設定")

protein_factor = st.slider("タンパク質係数 (g/kg)", 1.0, 1.5, 1.2, 0.1)

# ===== 摂取 =====
st.header("摂取状況")

provided_kcal = st.number_input("提供カロリー(kcal)", 0, 5000, 1500)
intake_kcal = st.number_input("摂取カロリー(kcal)", 0, 5000, 1200)

# ===== 体重増加 =====
st.header("体重増加計画")

target_weight = st.number_input("増やしたい体重(kg)", 0.0, 10.0, 1.0)
days = st.number_input("期間(日)", 1, 365, 30)

# ===== 計算 =====
if st.button("計算する"):

    # 理想体重
    ideal_weight = 22 * (height / 100) ** 2

    # BEE
    def harris_benedict(age, sex, height, weight):
        if sex == "male":
            return 66.5 + 13.75 * weight + 5.0 * height - 6.76 * age
        else:
            return 655.1 + 9.56 * weight + 1.85 * height - 4.68 * age

    bee = harris_benedict(age, sex, height, weight)
    bee_ideal = harris_benedict(age, sex, height, ideal_weight)

    # 運動
    exercise = mets * weight * (time / 60)

    # TEE
    tee = bee * stress * activity + exercise
    tee_ideal = bee_ideal * stress * activity + exercise

    # タンパク質
    protein = weight * protein_factor
    protein_ideal = ideal_weight * protein_factor

    # 増量
    extra_kcal = (target_weight * 10000) / days
    total_required_kcal = tee_ideal + extra_kcal

    # ===== 結果 =====
    st.header("結果")

    st.write(f"理想体重: {ideal_weight:.1f} kg")

    st.subheader("■ 現体重ベース")
    st.write(f"BEE: {bee:.0f} kcal")
    st.write(f"運動: {exercise:.0f} kcal")
    st.write(f"TEE: {tee:.0f} kcal")
    st.write(f"タンパク質: {protein:.1f} g")

    st.subheader("■ 理想体重ベース")
    st.write(f"BEE: {bee_ideal:.0f} kcal")
    st.write(f"運動: {exercise:.0f} kcal")
    st.write(f"TEE: {tee_ideal:.0f} kcal")
    st.write(f"タンパク質: {protein_ideal:.1f} g")

    st.subheader("■ 体重増加に必要なエネルギー")
    st.write(f"追加カロリー: +{extra_kcal:.0f} kcal/日")
    st.write(f"総必要カロリー: {total_required_kcal:.0f} kcal/日")

    # ===== 評価 =====
    st.header("評価")

    provided_deficit = total_required_kcal - provided_kcal
    intake_deficit = total_required_kcal - intake_kcal

    st.subheader("■ 提供カロリー評価")
    if provided_kcal < total_required_kcal:
        st.warning(f"提供不足：- {provided_deficit:.0f} kcal")
    else:
        st.success("提供カロリーは目標を満たしています")

    st.subheader("■ 摂取カロリー評価")
    if intake_kcal < total_required_kcal:
        st.error(f"⚠ 摂取不足：- {intake_deficit:.0f} kcal")
    else:
        st.success("摂取カロリーは目標達成レベル")

    # 摂取率
    intake_rate = (intake_kcal / total_required_kcal) * 100
    st.write(f"摂取率: {intake_rate:.0f} %")

    if intake_rate < 70:
        st.error("低栄養リスクが高い状態です")
    elif intake_rate < 90:
        st.warning("摂取量が不足しています")
    else:
        st.success("栄養状態は良好です")

    # ===== 保存 =====
    if name:
        st.session_state.patients[name] = {
            "年齢": age,
            "性別": sex,
            "身長": height,
            "体重": weight
        }
        st.success("患者データ保存しました")

    # ===== 履歴 =====
    st.session_state.history.append({
        "名前": name,
        "日付": record_date,
        "体重": weight,
        "TEE": round(tee_ideal, 0),
        "目標": round(total_required_kcal, 0),
        "摂取": intake_kcal
    })

# ===== 履歴 =====
st.header("経過（履歴）")

if st.session_state.history:
    df = pd.DataFrame(st.session_state.history)
    st.dataframe(df)

    if st.button("履歴クリア"):
        st.session_state.history = []
