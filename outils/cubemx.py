"""Règle firmware/g474/g474.ioc d'après la carte : repart du fichier actuel, le fait relire et enregistrer par STM32CubeMX, puis liste les réglages refusés.
D:/Tools/mcp/stm32cubemx-mcp/venv/Scripts/python.exe -X utf8 outils/cubemx.py [--essai]"""
import os, pathlib, re, shutil, sys, tempfile
W = str(pathlib.Path(__file__).resolve().parents[1]); os.environ["CUBEMX_MCP_ALLOWED_ROOTS"] = W; os.environ["CUBEMX_MCP_CUBEMX_PATH"] = os.path.expanduser("~/AppData/Local/Programs/STM32CubeMX/STM32CubeMX.exe")
from stm32cubemx_mcp.server import _settings
from stm32cubemx_mcp.cubemx import run_cubemx_script
F = W+"/firmware/g474/g474.ioc"; lire = lambda f: dict(l.split("=", 1) for l in open(f, encoding="utf-8").read().splitlines() if "=" in l)
E = lire(F); DEMANDE = {}
src = open(W+"/outils/schema.py", encoding="utf-8").read(); i = src.index("G474 = {"); G = {}; exec(src[i:src.index("}\n", i)+1], G); G = G["G474"]
def met(k, v): E[k] = DEMANDE[k] = str(v)
def ip(nom, **r):
    for k, v in r.items(): met(f"{nom}.{k}", v)
    E[f"{nom}.IPParameters"] = ",".join(dict.fromkeys(list(filter(None, E.get(f"{nom}.IPParameters", "").split(",")))+list(r)))
def broche(p, signal, mode=None, **g):
    for k in [k for k in E if k.startswith(p+".")]: del E[k]
    met(p+".Signal", signal); met(p+".GPIO_Label", re.sub(r"\W", "", G[p])); E[p+".Locked"] = "true"
    if mode: met(p+".Mode", mode)
    for k, v in g.items(): met(f"{p}.{k}", v)
    E[p+".GPIOParameters"] = ",".join(["GPIO_Label", *g])
def partage(p, *confs):   # broche analogique reliée à plusieurs périphériques
    s = f"SharedAnalog_{p}"
    for k in [k for k in E if k.startswith(f"SH.{s}.")]: del E[k]
    for i, c in enumerate(confs): met(f"SH.{s}.{i}", c)
    E[f"SH.{s}.ConfNb"] = str(len(confs))
# puce réellement achetée, broches déplacées par la version 0.5
met("Mcu.CPN", "STM32G474VET6")
for k in [k for k in E if k.startswith(("PA3.", "SH.SharedAnalog_PA3."))]: del E[k]
broche("PC5", "SharedAnalog_PC5"); partage("PC5", "OPAMP1_VINM1", "OPAMP1_VINM,Standalone"); broche("PD15", "GPIO_Input"); broche("PA0", "ADC1_IN1", "IN1-Single-Ended"); broche("PC0", "ADC1_IN6", "IN6-Single-Ended")
met("SH.S_TIM4_CH1.0", "TIM4_CH1,Encoder_Interface"); met("SH.S_TIM4_CH2.0", "TIM4_CH2,Encoder_Interface"); partage("PA2", "OPAMP1_VOUT,Standalone", "ADC1_IN3,IN3-Single-Ended"); partage("PA7", "ADC2_IN4,IN4-Single-Ended"); partage("PC1", "ADC2_IN7,IN7-Single-Ended", "COMP3_INP,INP")
for p in ("PC6", "PC7", "PB12", "PB13", "PB14", "PB15"):   # fronts rapides pour les transistors, repos imposé pendant le démarrage
    haut = p == "PC6"; met(p+".GPIO_PuPd", "GPIO_PULLUP" if haut else "GPIO_PULLDOWN"); met(p+".GPIO_Speed", "GPIO_SPEED_FREQ_VERY_HIGH" if p[1] == "B" else "GPIO_SPEED_FREQ_MEDIUM"); E[p+".GPIOParameters"] = "GPIO_Label,GPIO_PuPd,GPIO_Speed"
B = "SAI_A_Master"   # INMP441 : I2S, 24 bits utiles dans 32, 48 kHz, voie gauche
ip("SAI1", **{f"AudioMode-{B}": "SAI_MODEMASTER_RX", f"InitProtocol-{B}": "Enable", f"VirtualProtocol-{B}": "VM_BASIC_PROTOCOL", f"BasicDataSize-{B}": "SAI_PROTOCOL_DATASIZE_32BIT", f"AudioFrequency-{B}": "SAI_AUDIO_FREQUENCY_48K"})
ip("FDCAN1", NominalPrescaler=17, NominalTimeSeg1=15, NominalTimeSeg2=4, NominalSyncJumpWidth=4)   # 170 MHz / 17 / 20 = 500 kbit/s, échantillon à 80 %
ip("SPI3", BaudRatePrescaler="SPI_BAUDRATEPRESCALER_16")   # 10,6 MHz sur la barrette d'extension
ip("QUADSPI1", ClockPrescaler=2, FlashSize=22, ChipSelectHighTime="QSPI_CS_HIGH_TIME_4_CYCLE", SampleShifting="QSPI_SAMPLE_SHIFTING_HALFCYCLE", FifoThreshold=4)   # W25Q64 : 2^23 octets, 56,7 MHz
ip("TIM4", EncoderMode="TIM_ENCODERMODE_TI12", IC1Filter=15, IC2Filter=15, Period=65535)
ip("COMP3", InvertingInput="COMP_INPUT_MINUS_DAC3_CH1", Hysteresis="COMP_HYSTERESIS_20MV")   # surtension de sortie
ip("HRTIM1", **{f"Periode_T{t}": 27200 for t in "CD"}, **{f"PrescalerRatio_T{t}": "HRTIM_PRESCALERRATIO_MUL32" for t in "CD"})   # 170 MHz x 32 / 27200 = 200 kHz
for p, n in G.items():   # étiquettes à jour
    q = {"PF0": "PF0-OSC_IN", "PF1": "PF1-OSC_OUT"}.get(p, p)
    if q+".GPIO_Label" in E: E[q+".GPIO_Label"] = re.sub(r"[^A-Za-z0-9_]", "", n.replace("+", "P").replace("-", "N"))
P = sorted({v for k, v in E.items() if re.match(r"Mcu\.Pin\d+$", k) and v != "PA3"} | {"PC5", "PD15"}); E = {k: v for k, v in E.items() if not re.match(r"Mcu\.Pin(\d+|sNb)$", k)}; E.update({f"Mcu.Pin{i}": p for i, p in enumerate(P)}); E["Mcu.PinsNb"] = str(len(P))
I = [v for k, v in E.items() if re.match(r"Mcu\.IP\d+$", k)]+["ADC1", "ADC2", "TIM4"]; I = list(dict.fromkeys(I)); E = {k: v for k, v in E.items() if not re.match(r"Mcu\.IP(\d+|Nb)$", k)}; E.update({f"Mcu.IP{i}": p for i, p in enumerate(I)}); E["Mcu.IPNb"] = str(len(I))
t = pathlib.Path(tempfile.mkdtemp(dir=os.environ.get("TEMP"))); (t/"plan.ioc").write_text("#MicroXplorer Configuration settings - do not modify\n"+"".join(f"{k}={v}\n" for k, v in sorted(E.items())), encoding="utf-8", newline="\n")
run_cubemx_script([f'config load "{t/"plan.ioc"}"', f'config saveas "{t/"g474.ioc"}"', "exit"], _settings(), t)
R = lire(t/"g474.ioc"); perdus = {k: (v, R.get(k)) for k, v in DEMANDE.items() if R.get(k) != v}
print("puce", R.get("Mcu.CPN"), "| broches", R.get("Mcu.PinsNb"), "| périphériques", sorted(v for k, v in R.items() if re.match(r"Mcu\.IP\d+$", k)))
print("horloges : ", {k: R.get("RCC."+k) for k in ("SYSCLKFreq_VALUE", "HRTIM1Freq_Value", "USBFreq_Value", "SAI1Freq_Value")}); print("refusés ou modifiés par CubeMX :", *(f"\n  {k} : {a} -> {b}" for k, (a, b) in perdus.items()))
if "--essai" not in sys.argv: shutil.copy(t/"g474.ioc", F); print("enregistré")
