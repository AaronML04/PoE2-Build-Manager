"""PoE II Build Manager — desktop interface, v2.0."""
import os, subprocess, webbrowser, sys, shutil, threading, queue, math, tempfile, time
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog
from manager import (Manager, filter_files, search_key, PROGRESS_STAGES, PROFILE_ICONS,
                     safe_guide_url, read_build, build_guide, build_entries, build_levels, check_update, THEMES, MAX_COVER, encode_cover,
                     progress_fraction, skill_icon_key, clean_generated_files, compare_variants, level_text,
                     GUIDE_SITES, guide_search_url, direct_download_name, download_guide_file, find_iscc, build_installer)

BG="#0D1015"; PANEL="#151A22"; SIDE="#131820"; TILE="#1D2530"; GOLD="#E5BE76"; TEXT="#F1F2F4"; MUTED="#A3ADBA"; BORDER="#303A47"; GREEN="#87D6AA"; DEEP="#10141B"
SURFACE="#202936";SOFT="#2B3543";DANGER="#F1A2A7"

# Dark palettes keep contrast readable; users choose a preferred accent.
PALETTES={
    "gold":("#E5BE76","#403322","#F2D292"),
    "emerald":("#8CDBBA","#233E35","#B1EDD3"),
    "violet":("#C6A7F2","#392B4B","#DDC5FC"),
    "crimson":("#F0A5A9","#472B31","#FFC5C8"),
}
SELECT="#403322";ACCENT_LIGHT="#F2D292"

def apply_palette(theme):
    global GOLD,SELECT,ACCENT_LIGHT
    GOLD,SELECT,ACCENT_LIGHT=PALETTES.get(theme,PALETTES["gold"])

# The generated original emblem images are embedded below; no online assets needed.
ICON_DATA={'crossbow': 'iVBORw0KGgoAAAANSUhEUgAAADgAAAA4CAMAAACfWMssAAAAIGNIUk0AAHomAACAhAAA+gAAAIDoAAB1MAAA6mAAADqYAAAXcJy6UTwAAADzUExURQoTGxMbISUpKAILFzc1K5iCVnVnSdexbBUXGLyYWOe9cUg0FkY+LsqiV6R6OZlzN4RtQ4lkKWhIGZRpKUg7IxsTBw0WITgqFIRoN0tFNV5bSIN8YJyQbq+aaSojF7egaKmLVcekZPPamUwwDHRbMpl4QnFLGLWOUWFaRKqERsWdVjolCmRLJY5wPFU8GDMbA8OfYrOKRmhWNnhSG1xBG2xSKXZWJUcrB+W5Zk9GMicZBhYKAEEtElVLNAkICT8xGcaYSpFuNlY2CiEcFKRzLR8kJ1ZEJntiOLyRSriIOtSnWKyAOTo1KYReJIBXGo5kH2I8DB5DPvUAAAAHdElNRQfqDB0SNSMDfDTdAAACy0lEQVRIx+WW71uiQBDHyfXHEgmySIt3F6cJlC7iCYLnaqRimBXV///XHKepR10FvLrnuXkFM3yY2dnv7LMM83/bUSEfB4olkA8sV2C+lOwxlyclOKnyQi6wJiIpV3tgnZezLvJ0k7LOA7B7SVfkxgonWIGN7XM67Kj45eu3s7NKTa3Jle/Nb+VGgfkcBYVyqcm2+Na51NZ0zmDPmxets9JlAXyS7VLvXFSOu62WQUylp1l9vdL5wQ46uv0RCoqKwLLNpt46dshQcBVPsEadn91ulR0IvfG7JGjoA92kk8mEuCMy5Ia96XBIkDKlFLuCINrvcVedjjmZyLHRfp/K/nXPp7JM+rEj/tlQkLS3zIabzfsTutlyuCB+gKc9ihl/QWIXjFnqSe7u453FygLjmUfpTikQMrJpKRwGUN25ZBktXcDcFPckKNsANGYGTQgMuuHKSowHpGhpMn7pau+8VW7sOF9SmNCsK0kwTmqt9TG7nxko3t3Nhq8FrfY4LdRebYHM8dVbZ78gB1mkDZPfALc5desd/5Wu2pSM0OHnvs9gb5zoF5zrnIfvcaL3V27wO5TcDSZUin+Q6nw+9fDAOrhiXdX/OiggWJUPglTnAnbx2tpHj2wNvic6cK3Ypy/BQBQw4tbcLtRQHj5SOQhrJ9t4YIjEwDx5aUrZhZ8MFtS29UIihqYdydumKDjFKKurTb2ycztYtzdNWYWpTg8A6kp81shIlCIcp7M1Ne3xCqCpFaAX4SgAD/EepMS29XocEi2JhCbMdpoDRkWiKbZTV3kwiEThMUUz31iABt2n6xygalSrT1x2Lh6Xx0fLypFxKiJkoBygJTmcZORpauR5kZP9FgCRZ9y3oyAzKIuiIxEp+0ZaMw8502Xm7kBnwCOkrKPMiySjZWTdL0jmNTL9kcA/0zx3K+pINAcWT9biOeclEGac4QOZk/vX7BfTslI6kXw+JAAAACV0RVh0ZGF0ZTpjcmVhdGUAMjAyNi0xMi0yOVQxODo0OTo0NiswMDowMAqjzk8AAAAldEVYdGRhdGU6bW9kaWZ5ADIwMjYtMTItMjlUMTg6NDk6NDYrMDA6MDB7/nbzAAAAKHRFWHRkYXRlOnRpbWVzdGFtcAAyMDI2LTEyLTI5VDE4OjUzOjM0KzAwOjAwZx0AFQAAAABJRU5ErkJggg==', 'staff': 'iVBORw0KGgoAAAANSUhEUgAAADgAAAA4CAMAAACfWMssAAAAIGNIUk0AAHomAACAhAAA+gAAAIDoAAB1MAAA6mAAADqYAAAXcJy6UTwAAAD5UExURQoTHAMMGB4hIEU5Iw0WIAABDqqhfdS0chgSCRUYGXNYKvvpp+nDdnhSGSwtLOzDa/LXkKpxEzYzKMSeWLSBLaBuIk1MPq2MT+O2XOvYov/3sbufVKJzKMaSN1lDHpd7SEo0FGtVJM2OEtSoVHlJCIVVDUkwDFdEJLaMQ7yTSNunMJZmDFQ6EtGdRqR5MiIdE2lSHOzBUEAsEGZFF4JdIsaZSK6BN3ljJOu2Nf7MOreHN3BJEpRqKPvpjv/ke2hBDicZCFU1CnlgH5h3N5xwKIVqNM+nUUUqCTckC4daF5hmGSciGC4hDSAPADMbAIthIzYoExYOBWA/EMTgXuEAAAAHdElNRQfqDB0SNSMDfDTdAAAB5ElEQVRIx7XWWXOiQBAA4GkTFkZxJRhjNjEREW+OrIirARfGC/CO///HLNmHfdxiuipTvH7VTXdP1xDyJQeQrHCDkrfCN1FCOArFklzmDEkh+75XSsrdZ7L5MQVVBVpVSqX7WgEKal5J4aGeJfr44+m58fJKSDOvBFXWAFp6u2p0Ol0CvX7ekNWBRDI4vBuNDPOWqFa+tsBN23ZU8jb8qev6aEybdcvNByeWN20Kv2aV+Wymm8J729fy1cb237xAyFJd/B7qPeqFOceAulHE3ntCMF8s5kthteYZHxp6G7p9Wkxhw+UIkeLBi6s8dwfTRKM8EGi8TsN6xdrtXB6XXag980VlxQ6MKyDt76EriuGR90JCL5BW2/i053SZdHzLjNiYK8+/uYJbO5pd0wVeCm5ZCk7LM//WuRgHv2WZiHXls6KcYraVFCgThKPQk5dHRDxQH92ThoDEPn+UMaWhjcOlnWCg4Wwqaw0hzaTVv99jQibXLeYfsz6u7Q+MIzRgESYiOGF4wcHrmW9t/Dvs7GOqSkALbFzE2CsKGAevFqqqBIJyhHI0Zch2sBQFs3Y0MNfqc0HucBHBbCDhpM9wg+OJKWrkxmY5xuQKyVTuOBh4SWtXDCQQG8hZpWPkmxz7lv//+QNnPzwjDJW9nQAAACV0RVh0ZGF0ZTpjcmVhdGUAMjAyNi0xMi0yOVQxODo0OTo0NiswMDowMAqjzk8AAAAldEVYdGRhdGU6bW9kaWZ5ADIwMjYtMTItMjlUMTg6NDk6NDYrMDA6MDB7/nbzAAAAKHRFWHRkYXRlOnRpbWVzdGFtcAAyMDI2LTEyLTI5VDE4OjUzOjM0KzAwOjAwZx0AFQAAAABJRU5ErkJggg==', 'axe': 'iVBORw0KGgoAAAANSUhEUgAAADgAAAA4CAMAAACfWMssAAAAIGNIUk0AAHomAACAhAAA+gAAAIDoAAB1MAAA6mAAADqYAAAXcJy6UTwAAAD5UExURQkSGwILFwcIDTc3NFhJLiMmJh0hJaKcg8+wciMcFEs+KdW9hnJvX1lVRfbprOzSjlg2CpRtMfnmqL2sfpCHbP/1tYpiJ0QuETQzKxUWFmxFDrabZ+jQmIVXFltBHJeEWY11SKd6Nfzil7KAMpxwLIRdJSsiFe/HdKuERks8JLeFN/jXiaRuH9SrZMaYSalzJGxSKbaLRYdnNbeTUXlYJjcpFAkUIOa9asOaV5ZqKOSvUWhNIzYoFHxhNEg0GLB9MVM7F6R0K5NjHW5YMmhIGdWmUJdxNDglC0UrCZ99RcaQOI9yPxkTCmI9DCccC3pSGRUNAnRLEzUeA8x4wswAAAAHdElNRQfqDB0SNSMDfDTdAAADQUlEQVRIx72WfXeaShCHWTS52rQRbbMUvWiUV7HSQJZrCLgucRXT4CL3+3+YGo/Yc1qMldPT+WvfHmZ+w+7sctwfNABOjxQZX6n8vK56wZ92d/lPrf7z2Lur96ec8h+uG8Iva/hm6+PlmyT4dNOC4n4JqHzet6R2p/VvBbzJ3dTkbg72bnMQ9huDxsVREry/GVwpqrbv6YYp7TAwtEyzMbo6ylUGrWvTMr9Ud58Gt+PmzjngTNv+WhuMbo+5rBmjmnJnOXaVA7wE3Hvk/cfx4OJ+8oB823g0imWCDwOj4QR64DwYtV7PDKdXJq7e9zqt0f1MJNHYMHrFLjvGaPIUzl1K+w+TBZl3WjbCd+Pxg0ug61F7srCL8gM+LxYT2ydLNB/GJCJVs3a9iKaYRF5YvVsGWLFni2oROH+0FwrBAYFmdRkgDwuQrkLsUjh9xjTwNGv2bVoEut9sOyLY80JNecFBNxHlNUuC7vBFIfXtsNZXZ7AIbCp+3w/mePjcV5cWojrTBOYR12mq1hTjuzRKn2BRbqAvRz7uI9ON2SZuaphpYkJUlGwYsRBEJMrktAhM5Uz1Q6IGm0TieAbFBJFEkDc8l2xiFcVIFbKsCKRpBtUQQsZ23TqvB4TxyasKaUNmBEIho0UaSbbOIqqSeN8HOhWT/TGs/w8DNRVkUgSG2VpQfW3F8sluxw3zdkyhmq1TvWjrSFlb8H0qSGAfgV9zsnxlLGzBYomvsbbTWSbkfbYSVrG0n9OzGWwXRvrqUs7aqnzQDxhmUt7W5aWcQgkccbnN6+xH4piLknyq7veffHy0BNAnaP0AQ1s+gJ4SfUXHS4cEv1jNQ6i0Lx5CDWwFcscNSL5l13NypdG8woLnR5V7qz4CDi0OR4e9LPf/FLx7RNwJA9jcH3OAx1oe6svw9O0BpMtcYzPXKEm/devkFiOknwXkpjt+UoYDxKGlQE5EVCoF6lNYLwWKTkmPIiypkS1Pbpdi8xAuF2rYTeulNgBD5TRK6bgZlwp1RQVWAgPc2jm8XM4Cu1HDkr2zSTBUxtcL3z/vJO5yI7zeyCWyA3QhEwSuzI9s+3JchtsWYfl8hTsyoqW4bX0sV6t+9yn+t+w7XQqAyUE3DW0AAAAldEVYdGRhdGU6Y3JlYXRlADIwMjYtMTItMjlUMTg6NDk6NDYrMDA6MDAKo85PAAAAJXRFWHRkYXRlOm1vZGlmeQAyMDI2LTEyLTI5VDE4OjQ5OjQ2KzAwOjAwe/528wAAACh0RVh0ZGF0ZTp0aW1lc3RhbXAAMjAyNi0xMi0yOVQxODo1MzozNCswMDowMGcdABUAAAAASUVORK5CYII=', 'bow': 'iVBORw0KGgoAAAANSUhEUgAAADgAAAA4CAMAAACfWMssAAAAIGNIUk0AAHomAACAhAAA+gAAAIDoAAB1MAAA6mAAADqYAAAXcJy6UTwAAADeUExURQoSGwIMGE1DLmVWNQsKDLWGOjo0JkU7Jah3KzUpFhEZHygnIjEsIZN5RraMRGE/DkREOnpwT5aGWaaGSaR6NZpwLHJNGkgrBhUXGC4xLL6iZrSTU5p0NYRYGVg3CjkjByUZCp6OYtW1bcuhVoJdJVc7E+jDde7Fbi4gDWNMJ7mQSYhjKEc0GOS8b4xqNItvODYdAWpTK3tiNeW5ZpRtMVZFJ9KpWYxxQHdXJXJbMiMeFXlSGiojGa2ANpVpJhkUDR0iImhGFsCXTsSdV97AgUUvE3FECxgPBWE+EFlCHN8VcLIAAAAHdElNRQfqDB0SNSMDfDTdAAACQUlEQVRIx52Wa3faMAyGLa6hgbA24LhrLgyStWmAQgldIMFt1rFu//8PLQE7G905PTL6hIIfy0evLIsQBQNQWf0PV6ufSTaaLXUSCmtrHSWwQMiF3q31jL4SdfHp8so0jcGQWgwdEOD68vON7biWN2p4Ctz1l/HELyBW/NYDLAfk6uut6Vp3RzfEBoTW+OY+8jx29NpTLFefze2HhQgHbInlHldxbEqOwBopITzcPsW2dSdWgx4iuW+rxDeoV/mbLQ7sre5pOrCY5NprFAdZaBl2MlhUX5YMw5XoqL+L+HOVmTa6Zpg7GCYN4bxs8JeCpbbGxfmg3kUXG+TGbqdtj04XKUVhNfN7k1tudgQ22MwQoJMZ90RqsFIc1gZ8GMmUkg06MYRFtutuxSYKUsByFlUHVZEis5/SqrpDvBSNxOjLKkXfijKJrz/mrrwLgC5SQvb2WLPkLi28FGREHceTy3EB4UUvmnbQpD9FX4I2Tgqom896YsS5IzooWyLz8riaTF7naS474hr5OEG8S2PK8zdxUB3dEaMkGUb+m3TDDAumsRHEC6k9/hpC3gySZCS9ZYbkCEy1aRzI6lbRPovygSsl/1j7002ZQ7krH6ePtT/9EwLq90WgEH3OEuykPhUB1eYLkqdpGREYviPKkLxUHdZY7Sv7xfdQPDoKUsiQnIJCsf015nB2RsBDL94CejA5OavWybCDyQmY8f1vfGc7ASki4P+zMmRajtn/Pci6PY4cTN5ZFI3O4gAaGO7Mmf4A/gGJGDgbL13BLgAAACV0RVh0ZGF0ZTpjcmVhdGUAMjAyNi0xMi0yOVQxODo0OTo0NiswMDowMAqjzk8AAAAldEVYdGRhdGU6bW9kaWZ5ADIwMjYtMTItMjlUMTg6NDk6NDYrMDA6MDB7/nbzAAAAKHRFWHRkYXRlOnRpbWVzdGFtcAAyMDI2LTEyLTI5VDE4OjUzOjM0KzAwOjAwZx0AFQAAAABJRU5ErkJggg==', 'fist': 'iVBORw0KGgoAAAANSUhEUgAAADgAAAA4CAMAAACfWMssAAAAIGNIUk0AAHomAACAhAAA+gAAAIDoAAB1MAAA6mAAADqYAAAXcJy6UTwAAAD5UExURQkSGxUXGAILGHZsT8e4hrejb2JbRHpgMpF6SvrWfP7hjfXHaQkJC1NGLfnYhcmUPJZkG6uBOpGAV8GZUdekSu3HdP7sp+3CaJ9qHXVMEuW7Zv71q2pULNKdRJVoJdqrVfPMd+i2VoZYGLWPS+a2WNitWhUbILOKRXpRF2M9CcKNNs2WOLaCLbmFNHVIDNSwZad1KIZdIvLVjtfBhP7ll2lCDEk8JlY1CbB9MZdzNeCtUrF8K8iZRjokBpBcGIliJk0xCqBuI2hEE1c7EjEdBCcaCBoUCTUoFEYrByoiFUguCyIdFKh8NS8sInlVIEYzFpJuMuC+dv/3uyWtaKwAAAAHdElNRQfqDB0SNSMDfDTdAAADU0lEQVRIx82WXXfaOBCGsbNpAkls0zpQk1iAAkV2LOGwcWUIwsKyQUC+dv//j1mxp+f0bC9Wdq469895Z17NjKbR+J3C+ChmqqiNHZmTP04/1eY+nZ6dN1uti7PLWqrmVbNlXdi27bRPP19VJpUpX9zrjtV1v3q9zk3rvHp9tz7oN63BEN6Nxv2+X1Hz28n5BAXh/XAYgda1ix0CG5XI05uWNW0DJ45UotYoJA+zPytomue9gdV5nM1mUwKs1mAUJeOmdfFdR5pnI4z93vX1Y6dH015vZJMvXdsO59p3WESQwCd3afuQgdB1V9njwH8iRNN/5hzDgFNCoEMYI066Jr1Wd7HOpyeaXMUKJrRQwcoNo0FC283uMAqWrcH/V2luPYS8pGCMlZeMU8pxfxGSSdPGmaZKEaA1StPUCdiGyYKjGMOs2Q0h0oA7VR9eDJpu6snNZqOyTQJ3YQMidA+ZKEl/MOgqkpVlwSULnrBD2VYHbpPACd3haGE7VHJZHlUJLelO2zwi8JzI7rt4nXgrKGRRKqvoXoc1zF1AE2VJ+AS82I5Uj8uCUW2Fx9hzSQlcrRDEo8XQjx2S0IMeM41cUpQ9TyZ3d+PxtL+MV4RKLWWa369ymAEQp77ruiGOIcqpVtB8+XyWixytcRs+ZPAYXsAl1zpqLK2IbVeq60CK56+JSKiUjO20ib45UJaCCw/Etuvj58xLOGOGfvwPRZ5vNoWUOQjDKFbGUqo35hjvjxYwcgQ8Tl/jWE2YYFzba0dvwp7r8Dz1FzgRTKxyyehbhQ1nbgkhUmSx28dxFEjGBZOiyqdlUFnMZx0XLyMbIMjLkjMhqixVo9yG1uwePqzXCCIhjwvk9aUKab7Br45H3/+aZnmupuJyIwGoYmvjoDqFodHfnXuxf5+8lfE4o9oG+Fdyx1kpooUbi5V14yZx94lVUlT/i9FQM09ogPx+5HGP6Gf/Z75cbY2SJTCgpeQ1jgizkMxoMMnpYVPWOT5uJ3v19Rtbeah5doBlctSpe66YV4hWdPK/3O2y/VBpq/3CvSzbdwBWmN5fuG/PaRsDVOPxfug94wyDVVAbvLWzeYq8YFs3VUMgG+RJsq99OKpPOVedyj9wcV5udtsPHrkfOHB/4/gH71GT9+HkzB0AAAAldEVYdGRhdGU6Y3JlYXRlADIwMjYtMTItMjlUMTg6NDk6NDYrMDA6MDAKo85PAAAAJXRFWHRkYXRlOm1vZGlmeQAyMDI2LTEyLTI5VDE4OjQ5OjQ2KzAwOjAwe/528wAAACh0RVh0ZGF0ZTp0aW1lc3RhbXAAMjAyNi0xMi0yOVQxODo1MzozNCswMDowMGcdABUAAAAASUVORK5CYII=', 'skull': 'iVBORw0KGgoAAAANSUhEUgAAADgAAAA4CAMAAACfWMssAAAAIGNIUk0AAHomAACAhAAA+gAAAIDoAAB1MAAA6mAAADqYAAAXcJy6UTwAAAEOUExURQkSGwILGCcnImpULXBkRhUYGOW6ZFBIMsiYRLGSVRwfHzQpGdiqU5B2RR8hH7uSRZRiGaZ7NAcHBvTJbLeFNWdGFlhFJYZZGSgiGPjZhoNPCPbTebeMRDcrGNekSZVwNCEcFHxiNMKMNapyHEg0FoljKNiiPKBtIrmDLUU7KeW2Wt2wVc6VMlY8Fqh1KPnPaPLLc+/BXRcSCjolCf/ijuzCZnVMFPzppseTO4BbJNKeQ/zjmOOvTphpI7J9K/vutf7wsf74xfPZkdzJlHdXJf//z8+vaj8tE6yAOHtRF18+EKeERlg2CWM8CUQrCUswCuvGdC8cA8ygUBQOBCUZCJ9/RZ+KYMWbUHFECF1CGR/iObgAAAAHdElNRQfqDB0SNSMDfDTdAAADW0lEQVRIx82WX3uaSBTGnbZDcKURcEYkGkTU4OIytfgHAo4mqbUQEWOkjfn+X2Qnu73JxQp4tefCZ3gef7zv4RwOp1Q6EaB0Znw4kwQfP51JQu7iPBLw5cIggH+UQEXgYWHy8yUoVTkRFhW8kOQP1RrCRQVBXWlwqnTVAKWCmrBRbbauGuxQLyAKriGoa4J4BSEstfXcJLjogAoyeLHbA8x0NbdZWL0G/RsT8d1B508ApHZeSX1QAdgwDGto/GV1gG3klhT7AIoiufkyEr5q0Dbze8U9AJ1xtzlpTruN2XX+5wpY+SoVUXWbBrtFbqwELutt5HV5VyXKrV2gXetIs0ZTS1U13/c9Us8pB/uGz6mTSRDUas3RdG6Q2zyi4JIuBEt13eWdG7huMLI0Qvp58uwTNJyqwfL+/uHb/Z2rTgWP0lW2YF2kSBup7nL5fV2+dwO1NjQIpT+yzEKFEuJzo8C9W0rth0BVLW1AqTLLMAt6DKQDj2tOgnLYbjdZip6pUCWqZEjixwiJxNOs2hq3NnF5KjCjymC27Z0GIY4fPUQ9bTj/usG4bd1o3kI0URLj0071KE4835tPWW5z3BPm09rQW3jhOAts4F0icCNr+BQEU7qyHlxLE6whnyQ2PA0+7vs1NZjUkDGqobDZ5AfWRB1Zqz0+Deq7nvXcx6vQExes7tpA8au3eMXzu93pesCdbSSyLB8SRVTimP3sDuwyIfE4owESHDnOwXFkZ7yTwl2Sys5bRHFWHR1MUuffmD09Kb+51LSz2ly+5cfpGyrbxHVNW2bqaTrmo6xe/YiEn/t9ekjZ4ddnZK7YMd1v+Iy3GVQMw+PWm/6vNSe8yHJ/oAk/O5s1R8iicVITxlTzBf+lzPNaRz70EAmrvOB7npJRDkaa9Bhvt9tBiyV3oOYujrdHRYwzUmS9c4xTmNrUlA69V3klRrED9fiYPXWADtlUHVNSXUkbHIqzPfvwwDxfLPD2n4QiQfMQm42zf1om52gFEJNni3viBC3Mzu6d3TiStGeOQwaNsh7ne1BRWrQVhpJCoqwx9Z60lRdqPb/4VDpmDsb3odNXyvMKFp1CGNPEegMtUt0uvOiwfYOKJVh0s3qrHFixveqc7RG8Fvb5G6xkjYv/NFt85/xfxt9m/YQrhSA3dgAAACV0RVh0ZGF0ZTpjcmVhdGUAMjAyNi0xMi0yOVQxODo0OTo0NiswMDowMAqjzk8AAAAldEVYdGRhdGU6bW9kaWZ5ADIwMjYtMTItMjlUMTg6NDk6NDYrMDA6MDB7/nbzAAAAKHRFWHRkYXRlOnRpbWVzdGFtcAAyMDI2LTEyLTI5VDE4OjUzOjM0KzAwOjAwZx0AFQAAAABJRU5ErkJggg==', 'leaf': 'iVBORw0KGgoAAAANSUhEUgAAADgAAAA4CAMAAACfWMssAAAAIGNIUk0AAHomAACAhAAA+gAAAIDoAAB1MAAA6mAAADqYAAAXcJy6UTwAAAD5UExURQkSGwELGB0jJjg6NlVTQ3BoTygpJa6bbdGsZeS0WOa6Y+zDadm+gJWBVdSnU9KcQuKsTvPIcN7AghIaItaiScmaSLaUVKmHSJZ4Qox0SP/ikvTXir2TSKF9QnZWJUgvDjkjBkYpBDYcAFY1CWlMIcKMN0M6J5FtNWhGFlY6FGA+EmhCDHZKDWM+CpZpJoJtQq2DPDYpFSkjGCMdFBUXF4prNrJ8K4hiKoRcI8iUPmxZNkUyFntTGn1QDp1wK5pzNYVZGTYyJXNMFYhXFLWHOlNILicZB5NiG8SeUFxCG6FtIqh3Kqd8NY5gHXpiODcqFrKKSb2HLhsTCXPpsS4AAAAHdElNRQfqDB0SNSMDfDTdAAAC5UlEQVRIx92W23aaQBSGHROJaOMhETVqYWA0zmSUKExEIwXEU4wYU9//YYombdpGQVy96r8WF8B8/Jt9GIjF/rXAuyJT8bPzRCJxfhaPAAPAJS6SfGqr9JeLBHckCs4uk5lsNpfied4/8vmry/gRJLhOZAqCUCyVb25KF1eVSjWdSifPQ0nAFbO1r6IEZcWXjOqlapUXGnwihAS3QraJIZQRIne01UYyJMVUQVUL9yCE62AodzWd+eoS2qIUyQ98z+gPHgNIwA1UGeof2WVD8xtCSjNr2U5jFEB2VB/7/T5grkvbcke1XdU+bChakH26ao5d5E5Ms9+bHrAEnDXbc5U57h3tmKY1Nw4aDvc9EgznjqtSW6WqttcSaGR/KEydO05z4tLx8MCCg5HMzc6TSaiziDYroP68LBi2R8c4GPx7FsCiJ5DZzF21cCA2upn+OQygPhChS8iqRYJDqwlCYrue4955ryZjk2KnLQX3aznj5V58Z+F2tw6sCyLpi3e2ibrB4EP+adlj02zjrVOA10HGa7OkIqoHg6McbzlaZzLYZR88CkYmzTdUF6Gw9E8nPVdbTb7ruxM+mSyJWFTddjesGoCtTd189l8RgJd88gUqUFHCDK/j08fpNdBEvEtsMV+WFdjVNZlSFsRxZUHIFSYjoPp9yd2nnogia9tH6K3gzMSYV6h5SzW2WANm8Q9QltgOYCxst2K+o/dM1gQMl6JEIIsdKaDZjSUmogpcj2Blcyy326IYAPoSuy4eSlKUSdrVfeMYpaLV6kbg3rSeVNLLcVizfDYdNvgShvrRqfkptrL82Z1F/KxuDelGrB9fig9wDetNNIvM+SKvhhyhhr8ctf4rPiHSWGxo2OSUSBnuNCU9OgfWho1nJ0W6MAg8JVJiG1A7IdKF2KzDE15RHFSqSxS5iqBLsWdb427kRmXSqmZCiUTl/HabCz2qnFB/hvyfm+iRbnc6BDcncNtNJ+qf8f+pH2unaT0Fe/Q1AAAAJXRFWHRkYXRlOmNyZWF0ZQAyMDI2LTEyLTI5VDE4OjQ5OjQ2KzAwOjAwCqPOTwAAACV0RVh0ZGF0ZTptb2RpZnkAMjAyNi0xMi0yOVQxODo0OTo0NiswMDowMHv+dvMAAAAodEVYdGRhdGU6dGltZXN0YW1wADIwMjYtMTItMjlUMTg6NTM6MzQrMDA6MDBnHQAVAAAAAElFTkSuQmCC', 'daggers': 'iVBORw0KGgoAAAANSUhEUgAAADgAAAA4CAMAAACfWMssAAAAIGNIUk0AAHomAACAhAAA+gAAAIDoAAB1MAAA6mAAADqYAAAXcJy6UTwAAAD5UExURQkSGwILFyYiGamMVLeVVnlhNSUmI2hZN9CuaFlJKhUXGKV1KsmjWdzBfuzCbIliKOi8ZfTVi66BNkYzFT4xG3NJDZVvMcWZSCIdE9mpUaV7N3JMFVc2CS0gDWI8CJlzNoloMzcrFoRdIqiFR2hHFzclCkIrCWdBDVtBG3FXLGRKIygbCpl6Q0kxDaJ9QkQ7KXhXJ1U7FXFlR1BPQLSLRpiBUOe2WjY0KtirVrmSSwwJCJZpJHhSGrCXYg0XIBoSB+bEeB0gHsmeTIdaGBwiJLB+LrmIN4d3UfPGaMSPOk1IN/HLdrWoe/7ikJJiHfrUfeCtTo5gHIhWDs6hSm0AAAAHdElNRQfqDB0SNSMDfDTdAAADMUlEQVRIx+2W22KiSBCGaQ9RkRE8IKdGQLpBRQxkHaLCTjISiRMnmej7P8xANNmNC6gXe7VbdxT19V9d1V1AEP8dA4AAp4OSsCNXoVgqX50CK6Vq7Ygk69SXRr2Qi5E006Ra7U8k6LBdrsV2crPl2bogSvCzU4ZsT1G1XMVCX2chwkdpQMMcDEd5iqCt1kwDWkcxPMbWUB/mcfpYsww5Ze+yrYhapiapTgYymbokKSNlcp1Z0pJj8Fllw65OH16+K793fCQOsUVmgIRsdycOmURf3Vy9EeCPG5AcqrY4RTiTI0hs18pDkrj+WvWE64QcNxjq5pZoO0Mb80S28RbSp/rX2QxZSIn1ai2MVWaul0qOZRF5hnt6UVHmeEEALc6sQwJiMZz641KQk2hiVj+o/qk7i28fnm/E3VS/bwVmLgfKksRNFST/dX3Ad9xtLUMYZrc4bkHZDySI9JGrflyxSstVRAiRFN5mkCR40Fe+H/SDuTqIyoeoBy8acLQUSGFYr4G0fYLH4nxlW3d32HbEkcId+vi4FlURyrFfliJFTyPrP+jk5JOyZblqVygmIHjaMBMFW1bSw0V7tUq76kEkv4mQhmaoYsTcxIk9fFlTumvg/SVc9OspikCL+D0ouTZWuVnjCYCfz5uSiw20nxeARmn1Ae5hnAxC08ZjxquSj8/NJjJcKdhnWJDSD8F7zcAgbopZFaJic/M8hijsk6cn554crfo9Z6ncb5pFKL3453IJWe/D0f36FwWl8AIuIV9gcb2ummbo8xdwsdnjzWvDMQO/cBkHbhmPoXuBb1zGEQQlzCa9YGvD9kUkePSEuRnQth2It5fU5mnjUcikXQtFP/QLBMkqwzho61rQUDiuAsgzufguNRRz6wJSYuF0uTz53fyoaMPTTX8Qj9NCyCJK0M/dZWlNoS16W0PbsrQgPJ1Fgoo3c0J0eNBeWPF1fl5lKEbdBR/LdEKW8ypnSILKWt9Jf3vubEOBO6Ou32fLHfq0UmfXPUMSlJnt0dAG2o6jTu+wuoL/WEwLX2snJEFlCVO8Vv1kYedu6iDjo/xeglrGHwvQ1HzBzH8rUOCJ/+1ft99DzGCB7qEKmAAAACV0RVh0ZGF0ZTpjcmVhdGUAMjAyNi0xMi0yOVQxODo0OTo0NiswMDowMAqjzk8AAAAldEVYdGRhdGU6bW9kaWZ5ADIwMjYtMTItMjlUMTg6NDk6NDYrMDA6MDB7/nbzAAAAKHRFWHRkYXRlOnRpbWVzdGFtcAAyMDI2LTEyLTI5VDE4OjUzOjM0KzAwOjAwZx0AFQAAAABJRU5ErkJggg==', 'rune': 'iVBORw0KGgoAAAANSUhEUgAAADgAAAA4CAMAAACfWMssAAAAIGNIUk0AAHomAACAhAAA+gAAAIDoAAB1MAAA6mAAADqYAAAXcJy6UTwAAAD8UExURQkSGwILFzg1KRwhJauNThUXGAMEDWhSKue8aygiGdCtZ8WcUXtUGod1StSpUEgrCLiINzwwHFZKLPHMeVU8FYpkJ4xoMiQdE5h0NvXWhhQQDGRaRDgrFsaWQ6KTZyccDEc1GCcoJDslCf7vrnBHCWdHF6V7NUY7JJl8SohUBv3lmHVHBIZZFtrIjVk0A1hEG6p2GXVNEpdlFnhZJv3jifHNbvnXePjOVah3Jee3TbB3EsmZObZ3BmU7BKRoBLeJMMqMEEwuCJRpJdqmNcF+ANWYFJtjB4hVDMyWL5VbBOexMPG0JXdgLP7jb+anF/bDOruMHnU+APXHRoBbH8ye2iIAAAAHdElNRQfqDB0SNSMDfDTdAAADM0lEQVRIx+2WXZOaWBCGTxvOYXAUUXQUog5+RyEg+AUjOowGIs6qs+7//y/bbm0uUjUZwarcpS8sqOLhdL/9diMhvyPgVjBz43mfuJs4yvg74bZks/e5G0DK8mJBKqYmKSvJZVaRKKEpuYz8wKAq1SAdyUrKg/rpM9QbNYDkJJD8XUVlzewjaA2ulZiEFvfQVqHV4bqECr3+IKFCIPACA8qanS9DZIDySbWliFH2edT5ohsXVfEuGQcCPki/ImjmLCxQSKoN5fHQ5khBsDcWCBQzieShwA8AMiNF6XCm7Uww0UmyRDMco9CcKrPObGgbThHAmlw/EsXgNAKluSLLnYVrGDbqQ6TBNZIS1uwzSkVPlpVp48k0bMcC0JbCxyRK3xTbBPKeOBvN5pLfNQ3DEQirND4iKQXC3a2wSuRkeT5drh2zazg5QgRXyvzS7hS1zN4ZVUI4b3ZvP89Hy3Xg6F3nSQPy8izxv1heAK28nDUKOBmz+42uL7eK+C3cRsPheIySfe83aqV30VY+K3PmIz4j7uJhPN55z7v9697H2P6FzWxPuEZ/8F6mxRcztyniheFud36wHcfr3WFxPJ62bhnr29R6hbrwfq5VcyMh2TbLta33FvtBuJ/OxYq5QlX60grlfrfKi7MLzkYltPtSMKXAD4/H/aK/MvUyAV4yqx86oO1aQDTdfOntw/3ptGj8retDCnVppX5sHdDcKh7ZXZnPr+fD+WyjTmWAinGFQ9LOAZSH3ZWxWMwP0iqKIgpF9ypHiIoWo99jO/YO03msRwF6taJdXx4UtB4O0lpfPymdRrwOnnCSc0kmmRIbTeBEke911rF/RLF6QiIQ6kUC5SAK92Ic+W/4FivpltPwZxyEp93aDxGq15Mu1irOpfUanrd++Ib3ibecQNHTgH30gtfLevxvXSYCL2sOtNPCO+7IZZNrCUsEOqllCHCH/bEEhO8naOKPhoC1tGBwOAeE1KRqiu8cukDSGHew2IOkpuAuZM9VMyKU+4+pOAzIGURQcfZTcthMt854g6XELmQvR92knvkpqpt/jBuwS5XLxB38GdTctML8DwrGjX9Y6W2Z/gnyL6VLYgXXmDacAAAAJXRFWHRkYXRlOmNyZWF0ZQAyMDI2LTEyLTI5VDE4OjQ5OjQ2KzAwOjAwCqPOTwAAACV0RVh0ZGF0ZTptb2RpZnkAMjAyNi0xMi0yOVQxODo0OTo0NiswMDowMHv+dvMAAAAodEVYdGRhdGU6dGltZXN0YW1wADIwMjYtMTItMjlUMTg6NTM6MzQrMDA6MDBnHQAVAAAAAElFTkSuQmCC'}
ICON_RULES=[
    ("crossbow",("mercenario","mercenary","ballesta","crossbow","granada","grenade")),
    ("staff",("hechicera","sorceress","mage","mago")),
    ("axe",("guerrero","warrior","axe","mazo","titan","martillo")),
    ("bow",("exploradora","ranger","bow","arco","flecha")),
    ("fist",("monje","monk")),
    ("skull",("bruja","witch","minion","invocacion")),
    ("leaf",("druida","druid","cazadora","huntress")),
    ("daggers",("duelista","duelist","rogue","asesino")),
]

def icon_key(name):
    key=search_key(name)
    return next((icon for icon,words in ICON_RULES if any(word in key for word in words)),"rune")

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PoE II · Build Manager 2.0")
        if os.name=="nt":
            try:
                import ctypes
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PoE2.BuildManager.Desktop")
            except (OSError,AttributeError):pass
        icon=Path(__file__).resolve().with_name("app.ico")
        if icon.exists():
            try:self.iconbitmap(default=str(icon))
            except tk.TclError:pass
        w=min(1190,self.winfo_screenwidth()-32);h=min(740,self.winfo_screenheight()-100)
        self.geometry(f"{w}x{h}");self.minsize(min(900,w),min(580,h))
        self.configure(bg=BG);self.option_add("*Font",("Segoe UI",10))
        self.manager=Manager()
        self.theme=self.manager.preference("theme","gold")
        if self.theme not in THEMES:self.theme="gold"
        apply_palette(self.theme)
        self.cleanup_results=queue.Queue();self.cleanup_running=False;self.last_cleanup=None
        self.cover_key=None;self.hero_cover=None
        self.install_dir=Path(sys.executable if getattr(sys,"frozen",False) else __file__).resolve().parent
        self.update_state="idle";self.update_revision="";self.update_manual=False
        self.update_results=queue.Queue()
        self.lang=self.manager.preference("language","es")
        if self.lang not in ("es","en"):self.lang="es"
        self.view=self.manager.preference("view","cards")
        if self.view not in ("cards","list"):self.view="cards"
        self.file_sort=self.manager.preference("file_sort","progression")
        if self.file_sort not in ("name","progression"):self.file_sort="progression"
        self.group_sort=self.manager.preference("group_sort","name")
        if self.group_sort not in ("name","recent","progress","used"):self.group_sort="name"
        self.sidebar_visible=True;self.group=None;self.names=[];self.all_names=[];self.card_selected=set();self.card_anchor=None
        self.dnd=False
        try:
            from tkinterdnd2 import TkinterDnD,DND_FILES
            TkinterDnD._require(self)
            self.dnd_type=DND_FILES;self.dnd=True
        except (ImportError,RuntimeError,tk.TclError,OSError,AttributeError):pass
        self.images={};self.small_images={}
        for key,data in ICON_DATA.items():
            try:
                img=tk.PhotoImage(data=data,format="png")
                self.images[key]=img
                self.small_images[key]=img.subsample(2,2)
            except tk.TclError:pass
        self.style=ttk.Style(self);self.style.theme_use("clam")
        self.configure_styles()
        groups=self.manager.filtered_groups();self.group=groups[0] if groups else None
        self.render()
        self.after_idle(lambda:self.dark_title(self))
        if os.name=="nt":
            self.after(1200,self.start_update_check)
            if getattr(sys,"frozen",False):self.after(1800,self.start_cleanup)

    def configure_styles(self):
        self.style.configure("Slim.Vertical.TScrollbar",background="#353B46",troughcolor=DEEP,bordercolor=DEEP,lightcolor="#353B46",darkcolor="#353B46",arrowcolor=MUTED,arrowsize=9,borderwidth=0)
        self.style.map("Slim.Vertical.TScrollbar",background=[("active","#525966"),("pressed","#626A77")])
        self.style.layout("Clean.Treeview",[("Treeview.treearea",{"sticky":"nswe"})])
        self.style.configure("Clean.Treeview",background=SIDE,fieldbackground=SIDE,foreground=TEXT,rowheight=42,borderwidth=0,font=("Segoe UI",10))
        self.style.map("Clean.Treeview",background=[("selected",SELECT)],foreground=[("selected",GOLD)])
        self.style.configure("Treeview",background=SIDE,fieldbackground=SIDE,foreground=TEXT,rowheight=42,borderwidth=0,font=("Segoe UI",10))
        self.style.map("Treeview",background=[("selected",SELECT)],foreground=[("selected",GOLD)])
        self.style.configure("TCombobox",fieldbackground=TILE,background=TILE,foreground=TEXT,arrowcolor=GOLD,bordercolor=BORDER,padding=7)
        self.style.map("TCombobox",fieldbackground=[("readonly",TILE)],foreground=[("readonly",TEXT)])
        self.style.configure("Build.Horizontal.TProgressbar",troughcolor=DEEP,background=GOLD,bordercolor=DEEP,lightcolor=GOLD,darkcolor=GOLD,thickness=7)

    def paint_update_button(self):
        if not hasattr(self,"update_button"):return
        update=self.update_state=="available"
        label=self.l("↑ Actualizar app","↑ Update app") if update else self.l("Comprobando…","Checking…") if self.update_state=="checking" else self.l("Abriendo…","Opening…") if self.update_state=="launching" else self.l("Actualizaciones","Updates")
        self.update_button.config(text=label,bg=GOLD if update else TILE,fg=BG if update else TEXT)

    def start_update_check(self,manual=False):
        if self.update_state=="checking":
            self.update_manual|=manual
            return
        self.update_manual=manual
        self.update_state="checking";self.paint_update_button()
        def worker():
            try:result=check_update(self.install_dir)
            except Exception:result=("unavailable","")
            self.update_results.put(result)
        threading.Thread(target=worker,daemon=True).start()
        self.after(150,self.poll_update)

    def poll_update(self):
        try:state,revision=self.update_results.get_nowait()
        except queue.Empty:
            self.after(150,self.poll_update);return
        self.update_state=state;self.update_revision=revision
        self.paint_update_button()
        manual=self.update_manual;self.update_manual=False
        if manual:self.show_update_result()

    def update_clicked(self):
        if self.update_state=="launching":return
        if self.update_state=="available":self.show_update_result()
        else:self.start_update_check(True)

    def show_update_result(self):
        title=self.l("Actualizaciones","Updates")
        state=self.update_state
        if state=="current":
            self.info(title,self.l("Ya tienes la última revisión de develop.","You have the latest develop revision."))
        elif state in ("available","unknown"):
            question=self.l("Hay una actualización disponible. ¿Instalarla ahora? La app se cerrará temporalmente y se volverá a abrir. Tus builds y notas se conservan.","An update is available. Install now? The app will close temporarily and reopen. Your builds and notes are preserved.") if state=="available" else self.l("No se pudo identificar la revisión instalada. ¿Instalar la última versión de develop? Tus builds se conservan.","The installed revision could not be identified. Install the latest develop version? Your builds are preserved.")
            if self.confirm(title,question):self.launch_update()
        elif state=="missing_git":
            self.info(title,self.l("Necesitas Git for Windows para buscar actualizaciones.","Git for Windows is required to check for updates."))
        else:
            self.info(title,self.l("No se pudo consultar GitHub. Comprueba Internet y el acceso al repositorio privado. Puedes usar Actualizar.cmd para iniciar sesión o reintentar.","Could not reach GitHub. Check Internet and private repository access. Use Actualizar.cmd to sign in or retry."))

    def launch_update(self):
        title=self.l("Actualizaciones","Updates")
        if self.cleanup_running:
            self.info(title,self.l("Espera a que termine la limpieza de archivos.","Wait for file cleanup to finish."));return
        worker=self.install_dir/"manager.py"
        pyw=shutil.which("pyw");pythonw=shutil.which("pythonw")
        py=shutil.which("py");python=shutil.which("python")
        command=[pyw,"-3"] if pyw else [pythonw] if pythonw else [py,"-3"] if py else [python] if python else []
        if os.name!="nt" or not command or not worker.is_file():
            self.info(title,self.l("Se necesitan Python, Git y los archivos de la instalación. Usa Actualizar.cmd junto a la app.","Python, Git and the installation files are needed. Use Actualizar.cmd next to the app."))
            return
        env={k:v for k,v in os.environ.items() if not k.startswith("_PYI_") and k not in ("_MEIPASS2","PYTHONHOME","PYTHONPATH")}
        env["PYINSTALLER_RESET_ENVIRONMENT"]="1"
        handshake=None
        try:
            handshake=Path(tempfile.mkdtemp(prefix="PoE2UpdateUI-"))
            ready=handshake/"ready"
            if getattr(sys,"frozen",False):
                import ctypes
                ctypes.windll.kernel32.SetDllDirectoryW(None)
            try:
                process=subprocess.Popen(command+[str(worker),"--update-ui",str(self.install_dir),self.update_revision,str(os.getpid()),self.lang,self.theme,str(ready)],cwd=self.install_dir,env=env,creationflags=subprocess.CREATE_NO_WINDOW,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
            finally:
                if getattr(sys,"frozen",False):ctypes.windll.kernel32.SetDllDirectoryW(str(sys._MEIPASS))
        except OSError as exc:
            if handshake:shutil.rmtree(handshake,ignore_errors=True)
            self.info(title,str(exc));return
        self.update_state="launching";self.paint_update_button()
        started=time.monotonic()
        def await_window():
            if ready.is_file():
                shutil.rmtree(handshake,ignore_errors=True)
                self.destroy();return
            if (process.poll() not in (None,0)) or time.monotonic()-started>12:
                if process.poll() is None:process.terminate()
                shutil.rmtree(handshake,ignore_errors=True)
                self.update_state="available";self.paint_update_button()
                self.info(title,self.l("No se pudo abrir la ventana de actualización. La app sigue intacta. Puedes reintentar o usar Actualizar.cmd.","The update window could not open. Your app is unchanged. Retry or use Actualizar.cmd."))
                return
            self.after(150,await_window)
        self.after(150,await_window)

    def l(self,es,en):
        return en if self.lang=="en" else es
    def text(self,parent,text,size=10,color=TEXT,bg=PANEL,bold=False,**kw):
        return tk.Label(parent,text=text,font=("Segoe UI",size,"bold" if bold else "normal"),fg=color,bg=bg,**kw)
    def button(self,parent,text,command,primary=False,group=False,**kw):
        b=tk.Button(parent,text=text,command=command,bg=GOLD if primary else TILE,fg=BG if primary else TEXT,
                    activebackground=ACCENT_LIGHT if primary else SOFT,activeforeground=BG if primary else TEXT,
                    disabledforeground="#737E8C",relief="flat",bd=0,padx=12,pady=8,cursor="hand2",font=("Segoe UI",10,"bold" if primary else "normal"),
                    highlightthickness=0,takefocus=1,**kw)
        def enter(event):
            if str(b.cget("state"))!="disabled":
                b._hover_bg=b.cget("bg");b.config(bg=ACCENT_LIGHT if b._hover_bg==GOLD else SOFT if b._hover_bg==TILE else b._hover_bg)
        def leave(event):
            if hasattr(b,"_hover_bg"):
                before=b._hover_bg;del b._hover_bg
                if b.cget("bg") in (ACCENT_LIGHT,SOFT):b.config(bg=before)
        b.bind("<Enter>",enter,add="+");b.bind("<Leave>",leave,add="+")
        if group:self.group_controls.append(b)
        return b
    def entry(self,parent,var):
        return tk.Entry(parent,textvariable=var,bg=DEEP,fg=TEXT,insertbackground=TEXT,relief="flat",highlightthickness=1,
                        highlightbackground=BORDER,highlightcolor=GOLD,font=("Segoe UI",10))
    def combo(self,parent,values,current,callback):
        c=ttk.Combobox(parent,values=values,state="readonly",width=14)
        c.current(current);c.bind("<<ComboboxSelected>>",lambda e:callback(c.current()))
        return c
    def dark_title(self,window):
        if os.name!="nt":return
        try:
            import ctypes
            from ctypes import wintypes
            window.update_idletasks()
            get_parent=ctypes.windll.user32.GetParent
            get_parent.restype=wintypes.HWND
            get_parent.argtypes=[wintypes.HWND]
            hwnd=get_parent(window.winfo_id()) or window.winfo_id()
            value=ctypes.c_int(1)
            for attr in (20,19):
                if ctypes.windll.dwmapi.DwmSetWindowAttribute(wintypes.HWND(hwnd),attr,ctypes.byref(value),ctypes.sizeof(value))==0:break
        except Exception:pass
    def modal_window(self,title,width=450,parent=None):
        parent=parent or self
        dlg=tk.Toplevel(parent);dlg.withdraw();dlg.title(title);dlg.configure(bg=PANEL)
        dlg.transient(parent);dlg.resizable(False,False)
        tk.Frame(dlg,bg=GOLD,height=3).pack(fill="x",side="top")
        dlg._dialog_width=width
        dlg.bind("<Escape>",lambda e:dlg.destroy())
        return dlg
    def center_modal(self,dlg,parent):
        dlg.update_idletasks()
        width=min(dlg._dialog_width,dlg.winfo_screenwidth()-32);height=min(dlg.winfo_reqheight(),dlg.winfo_screenheight()-70)
        x=parent.winfo_rootx()+(parent.winfo_width()-width)//2
        y=parent.winfo_rooty()+(parent.winfo_height()-height)//2
        x=max(0,min(x,dlg.winfo_screenwidth()-width));y=max(0,min(y,dlg.winfo_screenheight()-height-40))
        dlg.geometry(f"{width}x{height}+{x}+{y}");dlg.deiconify();self.dark_title(dlg)
    def wait_modal(self,dlg,parent):
        previous=self.grab_current()
        self.center_modal(dlg,parent);dlg.grab_set();dlg.lift()
        focus=getattr(dlg,"_initial_focus",None)
        if focus is not None:focus.focus_set()
        dlg.wait_window()
        if previous is not None and previous.winfo_exists():previous.grab_set()
    def modal_heading(self,parent,title,icon=None,subtitle=None):
        row=tk.Frame(parent,bg=PANEL);row.pack(fill="x",pady=(0,16))
        if icon is not None:
            badge=tk.Label(row,text=icon,bg=SELECT,fg=GOLD,width=3,height=2,font=("Segoe UI",17,"bold"))
            badge.pack(side="left",padx=(0,12))
        copy=tk.Frame(row,bg=PANEL);copy.pack(side="left",fill="x",expand=True)
        self.text(copy,title,19,TEXT,PANEL,True,wraplength=390,justify="left",anchor="w").pack(fill="x")
        if subtitle:self.text(copy,subtitle,10,MUTED,PANEL,wraplength=385,justify="left",anchor="w").pack(fill="x",pady=(4,0))
        return row

    def ask_name(self,title,prompt,initialvalue="",parent=None):
        parent=parent or self;dlg=self.modal_window(title,480,parent)
        result=[None];body=tk.Frame(dlg,bg=PANEL,padx=24,pady=22);body.pack(fill="both",expand=True)
        hero=tk.Frame(body,bg=PANEL);hero.pack(fill="x",pady=(0,18))
        preview=tk.Label(hero,bg=SELECT,padx=7,pady=7);preview.pack(side="left",padx=(0,14))
        desc=tk.Frame(hero,bg=PANEL);desc.pack(side="left",fill="x",expand=True)
        self.text(desc,title,20,TEXT,PANEL,True,wraplength=315,justify="left",anchor="w").pack(fill="x")
        question,_,example=prompt.partition("\n")
        self.text(body,question.rstrip(":"),10,MUTED,PANEL,anchor="w").pack(fill="x",pady=(0,6))
        var=tk.StringVar(value=initialvalue)
        entry=self.entry(body,var);entry.pack(fill="x",ipady=10)
        if example:self.text(body,example,9,MUTED,PANEL,wraplength=410,justify="left").pack(anchor="w",pady=(6,0))
        tk.Frame(body,bg=BORDER,height=1).pack(fill="x",pady=(18,13))
        row=tk.Frame(body,bg=PANEL);row.pack(fill="x")
        def submit(event=None):
            value=var.get().strip()
            if value:result[0]=value;dlg.destroy()
        ok=self.button(row,self.l("Guardar cambios","Save changes") if initialvalue else self.l("Crear build","Create build"),submit,True);ok.pack(side="right")
        self.button(row,self.l("Cancelar","Cancel"),dlg.destroy).pack(side="right",padx=8)
        def preview_name(*args):
            key=icon_key(var.get())
            preview.config(image=self.images.get(key,""))
            ok.config(state="normal" if var.get().strip() else "disabled",bg=GOLD if var.get().strip() else TILE)
        var.trace_add("write",preview_name);preview_name();dlg.bind("<Return>",submit)
        dlg._initial_focus=entry
        if initialvalue:entry.selection_range(0,"end")
        self.wait_modal(dlg,parent)
        return result[0]

    def notice(self,title,body,parent=None,confirm=False):
        parent=parent or self;dlg=self.modal_window(title,510,parent);result=[False]
        pane=tk.Frame(dlg,bg=PANEL,padx=24,pady=20);pane.pack(fill="both",expand=True)
        destructive=confirm and any(word in title.lower() for word in ("eliminar","desinstalar","delete","uninstall"))
        self.modal_heading(pane,title,"!" if confirm else "i")
        message=tk.Frame(pane,bg=DEEP,padx=13,pady=12,highlightbackground=BORDER,highlightthickness=1);message.pack(fill="both",expand=True)
        if len(body)>420 or body.count("\n")>6:
            content=tk.Text(message,bg=DEEP,fg=TEXT,relief="flat",bd=0,wrap="word",height=9,width=43,padx=2,pady=3,highlightthickness=0)
            scroll=ttk.Scrollbar(message,orient="vertical",style="Slim.Vertical.TScrollbar",command=content.yview)
            scroll.pack(side="right",fill="y");content.pack(side="left",fill="both",expand=True);content.config(yscrollcommand=scroll.set)
            content.insert("1.0",body);content.config(state="disabled")
        else:self.text(message,body,11,TEXT,DEEP,wraplength=420,justify="left",anchor="w").pack(fill="x")
        row=tk.Frame(pane,bg=PANEL);row.pack(fill="x",pady=(17,0))
        def yes(event=None):result[0]=True;dlg.destroy()
        ok=self.button(row,self.l("Confirmar","Confirm") if confirm else self.l("Aceptar","OK"),yes,True);ok.pack(side="right")
        if destructive:ok.config(bg="#542D32",fg="#FFD1D1",activebackground="#743E44",activeforeground=TEXT)
        if confirm:
            cancel=self.button(row,self.l("Cancelar","Cancel"),dlg.destroy);cancel.pack(side="right",padx=8)
            dlg._initial_focus=cancel if destructive else ok
        else:dlg._initial_focus=ok
        if not destructive:dlg.bind("<Return>",yes)
        self.wait_modal(dlg,parent);return result[0]
    def info(self,title,body,parent=None):
        self.notice(title,body,parent)
    def confirm(self,title,body,parent=None):
        return self.notice(title,body,parent,True)
    def safely(self,fn):
        try:return fn()
        except Exception as exc:self.info("Build Manager",str(exc))

    def render(self):
        for widget in self.winfo_children():widget.destroy()
        self.group_controls=[]
        self.group_query=tk.StringVar();self.file_query=tk.StringVar()
        self.favorite_only=False;self.archived_only=bool(self.group and self.manager.is_archived(self.group));self.status_filter="all";self.card_selected=set();self.card_anchor=None
        header=tk.Frame(self,bg=SIDE,padx=20,pady=11);header.pack(fill="x")
        brand=tk.Frame(header,bg=SIDE);brand.pack(side="left")
        if "rune" in self.images:tk.Label(brand,image=self.images["rune"],bg=SIDE).pack(side="left",padx=(0,9))
        brand_copy=tk.Frame(brand,bg=SIDE);brand_copy.pack(side="left")
        self.text(brand_copy,"Build Manager",20,TEXT,SIDE,True,anchor="w").pack(fill="x")
        self.text(brand_copy,"POE II  ·  2.0",9,GOLD,SIDE,anchor="w").pack(fill="x")
        self.button(header,self.l("⚙ Ajustes","⚙ Settings"),self.settings).pack(side="right",padx=(6,0))
        self.update_button=self.button(header,self.l("Actualizaciones","Updates"),self.update_clicked)
        self.update_button.pack(side="right",padx=(6,0))
        self.paint_update_button()
        self.button(header,self.l("Herramientas","Tools"),self.toolbox).pack(side="right",padx=(6,0))
        self.button(header,"ES / EN",lambda:self.change_language(1 if self.lang=="es" else 0)).pack(side="right",padx=(6,0))
        self.sidebar_toggle=self.button(header,"☰",self.toggle_sidebar)
        self.sidebar_toggle.pack(side="right",padx=(6,0))
        tk.Frame(self,bg=BORDER,height=1).pack(fill="x")
        foot=tk.Frame(self,bg=SIDE,padx=20,pady=8);foot.pack(side="bottom",fill="x")
        self.status=self.text(foot,"",10,MUTED,SIDE);self.status.pack(side="left")
        self.button(foot,self.l("↗ BuildPlanner","↗ BuildPlanner"),self.open_game).pack(side="right")
        self.button(foot,self.l("↻ Actualizar vista","↻ Refresh view"),lambda:self.safely(self.refresh)).pack(side="right",padx=6)
        self.button(foot,self.l("Modo compacto","Compact mode"),lambda:self.show_assistant(True),group=True).pack(side="right",padx=6)
        body=tk.Frame(self,bg=BG,padx=14,pady=14);body.pack(fill="both",expand=True)
        self.sidebar=tk.Frame(body,bg=SIDE,width=244,padx=13,pady=15,highlightbackground=BORDER,highlightthickness=1);self.sidebar.pack_propagate(False)
        if self.sidebar_visible:self.sidebar.pack(side="left",fill="y",padx=(0,14))
        top=tk.Frame(self.sidebar,bg=SIDE);top.pack(fill="x")
        self.text(top,self.l("Mis builds","My builds"),15,TEXT,SIDE,True).pack(side="left")
        self.group_count=self.text(top,"0",10,GOLD,SELECT,padx=8,pady=3);self.group_count.pack(side="right")
        self.button(self.sidebar,self.l("+ Crear build","+ Create build"),self.add_group,True).pack(fill="x",pady=(14,12))
        self.side_filters=tk.Frame(self.sidebar,bg=SIDE)
        self.side_filters.pack(fill="x")
        self.text(self.side_filters,self.l("Buscar builds","Search builds"),9,MUTED,SIDE).pack(anchor="w",pady=(0,4))
        self.entry(self.side_filters,self.group_query).pack(fill="x",ipady=6)
        modes=tk.Frame(self.side_filters,bg=SIDE);modes.pack(fill="x",pady=(9,10))
        self.build_filter_buttons=[]
        for i,name in enumerate((self.l("Todas","All"),self.l("★","★"),self.l("Archivo","Archive"))):
            b=self.button(modes,name,lambda i=i:self.set_group_filter(i));b.pack(side="left",fill="x",expand=True,padx=(0,4 if i==0 else 0));self.build_filter_buttons.append(b)
        self.sort_combo=self.combo(self.side_filters,[self.l("Nombre A–Z","Name A–Z"),self.l("Recientes","Recent"),self.l("Progreso","Progress"),self.l("Último uso","Last used")],("name","recent","progress","used").index(self.group_sort),self.change_sort)
        self.sort_combo.pack(fill="x",pady=(0,8))
        self.tree_frame=tk.Frame(self.sidebar,bg=SIDE);self.tree_frame.pack(fill="both",expand=True)
        scroll=ttk.Scrollbar(self.tree_frame,orient="vertical",style="Slim.Vertical.TScrollbar")
        self.tree=ttk.Treeview(self.tree_frame,show="tree",selectmode="browse",style="Clean.Treeview");self.tree.pack(side="left",fill="both",expand=True)
        self.tree.config(yscrollcommand=lambda a,b:self.autoscroll(scroll,a,b,self.tree))
        scroll.config(command=self.tree.yview)
        self.tree.column("#0",width=190,minwidth=95,stretch=True)
        self.tree.bind("<<TreeviewSelect>>",self.on_tree_select)
        self.tree_example=self.text(self.tree_frame,"",10,MUTED,SIDE,justify="left",anchor="w",wraplength=180)
        self.side_manage=tk.Frame(self.sidebar,bg=SIDE)
        self.button(self.side_manage,self.l("Renombrar","Rename"),self.rename_group,group=True).pack(side="left",fill="x",expand=True,padx=(0,4))
        self.button(self.side_manage,self.l("Eliminar","Delete"),self.remove_group,group=True).pack(side="left",fill="x",expand=True)

        self.main=tk.Frame(body,bg=BG,padx=3,pady=1);self.main.pack(side="left",fill="both",expand=True)
        self.welcome=tk.Frame(self.main,bg=PANEL,highlightthickness=1,highlightbackground=BORDER)
        center=tk.Frame(self.welcome,bg=PANEL)
        center.place(relx=.5,rely=.48,anchor="center")
        if "rune" in self.images:tk.Label(center,image=self.images["rune"],bg=PANEL).pack(pady=(0,14))
        self.welcome_title=self.text(center,self.l("Crea tu primera build","Create your first build"),24,TEXT,PANEL,True,justify="center");self.welcome_title.pack()
        self.welcome_copy=self.text(center,self.l("Ponle un nombre a tu build e importa los archivos de tu guía.","Name your build and import its guide files."),11,MUTED,PANEL,wraplength=370,justify="center");self.welcome_copy.pack(pady=(8,20))
        self.welcome_create=self.button(center,self.l("+ Crear build","+ Create build"),self.add_group,True);self.welcome_create.pack(ipadx=18,ipady=3)
        self.welcome_example=self.text(center,self.l("Ej.: Mercenario de granadas","e.g. Grenade Mercenary"),10,"#727985",PANEL);self.welcome_example.pack(pady=(10,0))

        self.work=tk.Frame(self.main,bg=BG)
        hero_shell=tk.Frame(self.work,bg=PANEL,highlightbackground=BORDER,highlightthickness=1);hero_shell.pack(fill="x",pady=(0,13))
        tk.Frame(hero_shell,bg=GOLD,width=4).pack(side="left",fill="y")
        hero=tk.Frame(hero_shell,bg=PANEL,padx=14,pady=12);hero.pack(side="left",fill="both",expand=True)
        self.hero_icon=tk.Label(hero,bg=SELECT,padx=8,pady=8);self.hero_icon.pack(side="left",padx=(0,14))
        details=tk.Frame(hero,bg=PANEL);details.pack(side="left",fill="x",expand=True)
        self.heading=self.text(details,"",20,TEXT,PANEL,True,anchor="w",wraplength=285,justify="left");self.heading.pack(fill="x")
        self.count=self.text(details,"",10,MUTED,PANEL,anchor="w");self.count.pack(fill="x",pady=(4,0))
        progress_row=tk.Frame(details,bg=PANEL);progress_row.pack(fill="x",pady=(5,0))
        self.progress_bar=ttk.Progressbar(progress_row,style="Build.Horizontal.TProgressbar",maximum=100,length=105)
        self.progress_bar.pack(side="left")
        self.progress_label=self.text(progress_row,"",9,GOLD,PANEL);self.progress_label.pack(side="left",padx=7)
        actions=tk.Frame(hero,bg=PANEL);actions.pack(side="right",padx=(8,0))
        self.button(actions,self.l("Asistente","Assistant"),self.show_assistant,True,group=True).pack(fill="x")
        detail_row=tk.Frame(actions,bg=PANEL);detail_row.pack(fill="x",pady=(5,0))
        self.button(detail_row,self.l("Ficha","Details"),self.show_details,group=True).pack(side="left",fill="x",expand=True)
        self.favorite_button=self.button(detail_row,"☆",self.toggle_favorite,group=True);self.favorite_button.pack(side="right",padx=(4,0))
        imports=tk.Frame(self.work,bg=BG);imports.pack(fill="x",pady=(0,9))
        self.text(imports,self.l("Archivos","Files"),16,TEXT,BG,True).pack(side="left")
        self.button(imports,self.l("+ Importar","+ Import"),self.import_files,True,group=True).pack(side="right")
        self.button(imports,self.l("Desde el juego","From game"),self.import_existing,group=True).pack(side="right",padx=6)
        self.button(imports,self.l("Carpeta","Folder"),self.open_library,group=True).pack(side="right")
        toolbar=tk.Frame(self.work,bg=BG);toolbar.pack(fill="x",pady=(0,8))
        self.text(toolbar,self.l("Buscar","Search"),10,MUTED,BG).pack(side="left",padx=(0,7))
        self.entry(toolbar,self.file_query).pack(side="left",fill="x",expand=True,ipady=5,padx=(0,8))
        self.list_btn=self.button(toolbar,self.l("Lista","List"),lambda:self.set_view("list"));self.list_btn.pack(side="right",padx=(4,0))
        self.cards_btn=self.button(toolbar,self.l("Tarjetas","Cards"),lambda:self.set_view("cards"));self.cards_btn.pack(side="right")
        file_order=self.combo(toolbar,[self.l("Por progresión","Progression"),self.l("Por nombre","Name")],("progression","name").index(self.file_sort),self.change_file_sort)
        file_order.config(width=13);file_order.pack(side="right",padx=(0,7))
        filters=tk.Frame(self.work,bg=BG);filters.pack(fill="x",pady=(0,10))
        self.status_buttons=[]
        for i,name in enumerate((self.l("Todos","All"),self.l("Activos","Active"),self.l("Externos","External"),self.l("Inactivos","Inactive"))):
            b=self.button(filters,name,lambda i=i:self.set_status_filter(i));b.pack(side="left",padx=(0,5));self.status_buttons.append(b)
        self.selection_status=self.text(filters,"",10,MUTED,BG);self.selection_status.pack(side="right")

        self.host=tk.Frame(self.work,bg=DEEP,highlightbackground=BORDER,highlightthickness=1);self.host.pack(fill="both",expand=True)
        self.list_frame=tk.Frame(self.host,bg=DEEP)
        scrollbar=ttk.Scrollbar(self.list_frame,orient="vertical",style="Slim.Vertical.TScrollbar")
        self.listbox=tk.Listbox(self.list_frame,bg=DEEP,fg=TEXT,selectmode="extended",
            selectbackground=SELECT,selectforeground=GOLD,highlightthickness=0,relief="flat",font=("Segoe UI",11),exportselection=False,activestyle="none",bd=0)
        self.listbox.pack(fill="both",expand=True);scrollbar.config(command=self.listbox.yview)
        self.listbox.config(yscrollcommand=lambda a,b:self.autoscroll(scrollbar,a,b,self.listbox))
        self.listbox.bind("<Double-Button-1>",self.list_details)
        self.listbox.bind("<<ListboxSelect>>",lambda e:self.update_selection())
        self.card_frame=tk.Frame(self.host,bg=DEEP)
        self.canvas=tk.Canvas(self.card_frame,bg=DEEP,highlightthickness=0)
        card_scroll=ttk.Scrollbar(self.card_frame,orient="vertical",style="Slim.Vertical.TScrollbar",command=self.canvas.yview)
        self.canvas.pack(side="left",fill="both",expand=True)
        self.canvas.config(yscrollcommand=lambda a,b:self.autoscroll(card_scroll,a,b,self.canvas))
        self.card_inner=tk.Frame(self.canvas,bg=DEEP,padx=8,pady=8)
        self.card_window=self.canvas.create_window((0,0),window=self.card_inner,anchor="nw")
        self.card_inner.bind("<Configure>",lambda e:self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>",self.resize_cards)
        self.canvas.bind("<MouseWheel>",self.scroll_cards)
        self.empty_hint=self.text(self.host,"",13,MUTED,DEEP,justify="center",wraplength=400)
        self.drop_hint=self.text(self.work,self.l("Arrastra archivos .build o ZIP aquí" if self.dnd else "Importa archivos .build o ZIP desde el botón","Drop .build or ZIP files here" if self.dnd else "Import .build or ZIP files using the button"),9,MUTED,BG)
        self.drop_hint.pack(anchor="w",pady=(6,0))
        selection_bar=tk.Frame(self.work,bg=SIDE,padx=10,pady=9,highlightbackground=BORDER,highlightthickness=1);selection_bar.pack(fill="x",pady=(9,0))
        self.activate_build_btn=self.button(selection_bar,self.l("Activar build","Activate build"),lambda:self.activate(True),True,group=True);self.activate_build_btn.pack(side="left")
        self.activate_selection_btn=self.button(selection_bar,self.l("Activar selección","Activate selection"),lambda:self.activate(False),group=True);self.activate_selection_btn.pack(side="left",padx=7)
        self.file_actions_btn=self.button(selection_bar,self.l("Más acciones","More actions"),self.file_actions,group=True);self.file_actions_btn.pack(side="left")
        self.button(selection_bar,self.l("Desactivar","Deactivate"),self.deactivate).pack(side="right")

        self.register_drop_zone()
        self.group_query.trace_add("write",lambda *a:self.safely(self.apply_group_filter))
        self.file_query.trace_add("write",lambda *a:self.safely(self.refresh_files))
        self.refresh_groups();self.refresh()

    def register_drop_zone(self):
        if self.dnd:
            for widget in (self.host,self.listbox,self.canvas,self.card_inner,self.empty_hint,self.drop_hint,self.tree,self.welcome):
                self.register_drop(widget)
    def autoscroll(self,scroll,first,last,sibling):
        scroll.set(first,last)
        visible=float(first)>0.001 or float(last)<0.999
        if visible and not scroll.winfo_manager():scroll.pack(side="right",fill="y",before=sibling)
        elif not visible and scroll.winfo_manager():scroll.pack_forget()
    def paint_segments(self,buttons,index):
        for i,b in enumerate(buttons):
            b.config(bg=SELECT if i==index else TILE,fg=GOLD if i==index else MUTED)
    def update_selection(self):
        if not hasattr(self,"selection_status"):return
        n=len(self.selected())
        self.selection_status.config(text=self.l(f"{n} seleccionados",f"{n} selected") if n else "")
        self.activate_selection_btn.config(state="normal" if n else "disabled")
        self.file_actions_btn.config(state="normal" if n else "disabled")
        self.activate_build_btn.config(state="normal" if self.all_names else "disabled",bg=GOLD if self.all_names else TILE,fg=BG if self.all_names else MUTED)
    def file_actions(self):
        if not self.selected():return
        choices=[(self.l("Ver detalles","View details"),self.show_details),
                 (self.l("Renombrar archivo","Rename file"),self.rename),
                 (self.l("Mover a otra build","Move to another build"),self.move_selected),
                 (self.l("Buscar duplicados","Find duplicates"),self.show_duplicates),
                 (self.l("Eliminar archivos","Delete files"),self.remove)]
        dlg=self.modal_window(self.l("Acciones de archivo","File actions"),400)
        header=tk.Frame(dlg,bg=PANEL,padx=22,pady=18);header.pack(fill="x")
        self.modal_heading(header,self.l("Acciones de archivo","File actions"),"⋯")
        for label,action in choices:
            self.button(dlg,label,lambda a=action:(dlg.destroy(),a())).pack(fill="x",padx=22,pady=3)
        self.button(dlg,self.l("Cancelar","Cancel"),dlg.destroy).pack(anchor="e",padx=22,pady=18)
        self.center_modal(dlg,self)
        dlg.grab_set()

    def register_drop(self,widget):
        try:widget.drop_target_register(self.dnd_type);widget.dnd_bind("<<Drop>>",self.on_drop)
        except (tk.TclError,AttributeError):pass
    def on_drop(self,event):
        def action():
            files=[p for p in self.tk.splitlist(event.data) if Path(p).is_file() and Path(p).suffix.lower() in (".build",".zip")]
            if not files:return self.info("Build Manager",self.l("Solo se admiten archivos .build o ZIP.","Only .build or ZIP files are supported."))
            if not self.group:
                self.add_group()
                if not self.group:return
            self.import_paths(files)
        self.safely(action)
        return "copy"
    def change_language(self,index):
        self.lang=("es","en")[index];self.manager.set_preference("language",self.lang);self.render()
    def toggle_sidebar(self):
        self.sidebar_visible=not self.sidebar_visible
        if self.sidebar_visible:self.sidebar.pack(side="left",fill="y",before=self.main,padx=(0,12))
        else:self.sidebar.pack_forget()
        self.sidebar_toggle.config(text="☰")
    def set_group_filter(self,index):
        self.favorite_only=index==1;self.archived_only=index==2;self.paint_segments(self.build_filter_buttons,index);self.apply_group_filter()
    def set_status_filter(self,index):
        self.status_filter=("all","activa","externa","inactive")[index];self.paint_segments(self.status_buttons,index);self.refresh_files()
    def apply_group_filter(self):
        groups=self.manager.filtered_groups(self.group_query.get(),self.favorite_only,self.group_sort,self.archived_only)
        if self.group not in groups:
            self.group=groups[0] if groups else None
            self.card_selected.clear();self.listbox.selection_clear(0,"end")
        self.refresh_groups();self.refresh()
    def refresh_groups(self):
        groups=self.manager.filtered_groups(self.group_query.get(),self.favorite_only,self.group_sort,self.archived_only);favorites=self.manager.favorites()
        opened={g for g in groups if self.tree.exists(g) and self.tree.item(g,"open")}
        nodes=self.tree.get_children()
        if nodes:self.tree.delete(*nodes)
        for group in groups:
            parent,_,name=group.rpartition("/")
            params={"image":self.small_images[self.profile_icon(group)]} if self.profile_icon(group) in self.small_images else {}
            self.tree.insert(parent,"end",iid=group,text=("★ " if group in favorites else "")+name,open=group in opened or not parent,**params)
        if self.group and self.tree.exists(self.group):self.tree.selection_set(self.group);self.tree.see(self.group)
        total=len(self.manager.groups())
        self.group_count.config(text=str(total))
        self.paint_segments(self.build_filter_buttons,2 if self.archived_only else int(self.favorite_only))
        if total and not self.side_filters.winfo_manager():self.side_filters.pack(fill="x",before=self.tree_frame)
        elif not total:self.side_filters.pack_forget()
        if total and self.group and not self.side_manage.winfo_manager():self.side_manage.pack(fill="x",pady=(8,0))
        elif not self.group:self.side_manage.pack_forget()
        if groups:self.tree_example.place_forget()
        else:
            self.tree_example.config(text=self.l("Sin coincidencias","No matches") if self.manager.groups() else self.l("Todavía no tienes builds.\n\nEj.: Mercenario de granadas","No builds yet.\n\ne.g. Grenade Mercenary"))
            self.tree_example.place(x=6,y=12)
    def on_tree_select(self,event=None):
        items=self.tree.selection()
        if items and items[0]!=self.group:
            self.group=items[0];self.card_selected.clear();self.listbox.selection_clear(0,"end");self.file_query.set("");self.safely(self.refresh)
    def select_group(self,group):
        self.group=group
        self.favorite_only=False;self.archived_only=bool(group and self.manager.is_archived(group));self.paint_segments(self.build_filter_buttons,2 if self.archived_only else 0)
        if self.group_query.get():self.group_query.set("")
        self.card_selected.clear();self.listbox.selection_clear(0,"end");self.file_query.set("")
        self.refresh_groups();self.refresh()
    def toggle_favorite(self):
        if self.group:
            self.safely(lambda:(self.manager.toggle_favorite(self.group),self.apply_group_filter()))
    def refresh(self):
        groups=self.manager.groups()
        if self.group is not None and self.group not in groups:self.group=None
        for button in self.group_controls:button.config(state="normal" if self.group else "disabled")
        if self.group:
            self.welcome.pack_forget()
            if not self.work.winfo_manager():self.work.pack(fill="both",expand=True)
            if not self.side_manage.winfo_manager():self.side_manage.pack(fill="x",pady=(8,0))
        else:
            self.work.pack_forget();self.side_manage.pack_forget()
            if not self.welcome.winfo_manager():self.welcome.pack(fill="both",expand=True)
            filtered=bool(groups)
            self.welcome_title.config(text=self.l("No hay coincidencias","No matches") if filtered else self.l("Crea tu primera build","Create your first build"))
            self.welcome_copy.config(text=self.l("Cambia el filtro o crea una build nueva.","Change the filter or create a new build.") if filtered else self.l("Ponle un nombre a tu build e importa los archivos de tu guía.","Name your build and import its guide files."))
            self.welcome_example.config(text="" if filtered else self.l("Ej.: Mercenario de granadas","e.g. Grenade Mercenary"))
        key=self.profile_icon(self.group)
        cover=self.manager.profile(self.group)["cover"] if self.group else ""
        if self.cover_key!=cover:
            self.cover_key=cover;self.hero_cover=self.make_cover(cover)
        self.hero_icon.config(image=self.hero_cover or self.images.get(key,""))
        self.heading.config(text=self.group.replace("/","  /  ") if self.group else self.l("Tu biblioteca","Your library"))
        self.favorite_button.config(text="★" if self.group in self.manager.favorites() else "☆")
        self.refresh_files()
        self.status.config(text=self.l(f"● {self.manager.active_count()} activas  ·  {len(self.manager.existing_builds())} externas",f"● {self.manager.active_count()} active  ·  {len(self.manager.existing_builds())} external"))
    def status_text(self,status):
        return self.l("Activa","Active") if status=="activa" else self.l("Externa","External") if status=="externa" else self.l("Inactiva","Inactive")
    def refresh_files(self,previous=None):
        if not hasattr(self,"host"):return
        previous=set(self.selected()) if previous is None else set(previous)
        self.all_names=[p.name for p in self.manager.sorted_builds(self.group,self.file_sort)] if self.group else []
        self.validation={n:self.manager.analysis(self.group,n)[1] for n in self.all_names} if self.group else {}
        self.statuses=self.manager.active_statuses(self.group) if self.group else {}
        self.names=filter_files(self.all_names,self.statuses,self.file_query.get(),self.status_filter)
        self.card_selected=previous & set(self.names)
        self.count.config(text=self.l(f"{len(self.names)} de {len(self.all_names)} archivos",f"{len(self.names)} of {len(self.all_names)} files") if self.group else self.l("Crea una build para importar archivos.","Create a build to import files."))
        if self.group:
            profile=self.manager.profile(self.group)
            done=len(profile["progress"])
            percent=round(progress_fraction(profile["progress"])*100)
            self.progress_bar.config(value=percent)
            self.progress_label.config(text=f"{percent}%  ·  {done}/{len(PROGRESS_STAGES)} "+self.l("etapas","stages"))
        else:
            self.progress_bar.config(value=0);self.progress_label.config(text="")
        self.listbox.delete(0,"end")
        for idx,name in enumerate(self.names):
            status=self.statuses.get(name,"")
            self.listbox.insert("end",f"  {self.status_text(status):<10}  {'⚠ ' if self.validation.get(name) else ''}{name}")
            self.listbox.itemconfig(idx,background=SURFACE if idx%2==0 else DEEP,
                                    foreground=GREEN if status=="activa" else GOLD if status=="externa" else TEXT)
            if name in self.card_selected:self.listbox.selection_set(idx)
        self.empty_hint.place_forget()
        self.list_frame.pack_forget();self.card_frame.pack_forget()
        self.paint_segments([self.cards_btn,self.list_btn],0 if self.view=="cards" else 1)
        self.paint_segments(self.status_buttons,("all","activa","externa","inactive").index(self.status_filter))
        if self.view=="cards":self.card_frame.pack(fill="both",expand=True);self.render_cards()
        else:self.list_frame.pack(fill="both",expand=True)
        if not self.names:
            text=self.l("Sin coincidencias","No matches") if self.all_names else self.l("Importa los archivos .build o ZIP de tu guía","Import your guide's .build or ZIP files") if self.group else self.l("Crea tu primera build\nEj.: Mercenario de granadas","Create your first build\ne.g. Grenade Mercenary")
            self.empty_hint.config(text=text);self.empty_hint.place(relx=.5,rely=.5,anchor="center")
        self.update_selection()
    def set_view(self,view):
        previous=set(self.selected())
        self.view=view;self.manager.set_preference("view",view);self.refresh_files(previous)
    def resize_cards(self,event):
        self.canvas.itemconfigure(self.card_window,width=event.width)
        if self.view=="cards":self.render_cards()
    def scroll_cards(self,event):
        self.canvas.yview_scroll(-int(event.delta/120) if event.delta else 0,"units")
        return "break"
    def render_cards(self):
        for widget in self.card_inner.winfo_children():widget.destroy()
        columns=2 if self.canvas.winfo_width()>610 else 1
        wrap=max(95,min(330,(self.canvas.winfo_width()-48)//columns-94))
        for col in range(2):self.card_inner.grid_columnconfigure(col,weight=1 if col<columns else 0,uniform="cards" if col<columns else "")
        self.card_buttons={}
        for i,name in enumerate(self.names):
            status=self.statuses.get(name,"");selected=name in self.card_selected
            card=tk.Frame(self.card_inner,bg=SURFACE,highlightthickness=1,highlightbackground=BORDER,padx=12,pady=10)
            card.grid(row=i//columns,column=i%columns,padx=5,pady=5,sticky="nsew")
            top=tk.Frame(card,bg=SURFACE);top.pack(fill="x")
            key=self.profile_icon(self.group)
            icon=tk.Label(top,image=self.small_images.get(key,""),bg=SURFACE)
            icon.pack(side="left",padx=(0,8))
            title=tk.Button(top,text=Path(name).stem,command=lambda n=name:self.toggle_card(n),
                            bg=SURFACE,fg=TEXT,activebackground=SELECT,activeforeground=GOLD,anchor="w",justify="left",
                            relief="flat",bd=0,padx=0,pady=3,wraplength=wrap,font=("Segoe UI",11,"bold"),cursor="hand2",takefocus=1)
            title.pack(side="left",fill="x",expand=True)
            selected_label=tk.Label(top,text="",bg=SURFACE,fg=MUTED,width=2,font=("Segoe UI",13,"bold"),cursor="hand2")
            selected_label.pack(side="right",padx=(5,0))
            bottom=tk.Frame(card,bg=SURFACE);bottom.pack(fill="x",pady=(7,0))
            label=self.text(bottom,("⚠ "+self.l("Revisar formato","Check format")) if self.validation.get(name) else "● "+self.status_text(status),9,GOLD if self.validation.get(name) or status=="externa" else GREEN if status=="activa" else MUTED,SURFACE,anchor="w")
            label.pack(side="left")
            details=tk.Button(bottom,text=self.l("Ficha  ›","Details  ›"),command=lambda n=name:self.show_details(n),bg=SURFACE,fg=GOLD,activebackground=SELECT,activeforeground=GOLD,relief="flat",bd=0,padx=7,pady=3,cursor="hand2",font=("Segoe UI",9,"bold"))
            details.pack(side="right")
            self.card_buttons[name]=(card,top,icon,title,selected_label,bottom,label,details)
            for widget in (card,top,icon,selected_label,bottom,label):
                widget.bind("<Button-1>",lambda e,n=name:self.toggle_card(n))
                widget.bind("<Double-Button-1>",lambda e,n=name:(self.show_details(n),"break")[1])
            title.bind("<Double-Button-1>",lambda e,n=name:(self.show_details(n),"break")[1])
            for widget in (card,top,icon,title,selected_label,bottom,label,details):
                widget.bind("<MouseWheel>",self.scroll_cards)
                if self.dnd:self.register_drop(widget)
            self.paint_card(name,selected)
    def paint_card(self,name,selected):
        widgets=self.card_buttons.get(name)
        if not widgets:return
        card,top,icon,title,selected_label,bottom,label,details=widgets
        color=SELECT if selected else SURFACE
        card.config(bg=color,highlightbackground=GOLD if selected else BORDER)
        for widget in (top,icon,title,selected_label,bottom,label,details):widget.config(bg=color)
        title.config(fg=GOLD if selected else TEXT)
        selected_label.config(text="✓" if selected else "○",fg=GOLD if selected else MUTED)
    def toggle_card(self,name):
        if name in self.card_selected:self.card_selected.remove(name)
        else:self.card_selected.add(name)
        self.paint_card(name,name in self.card_selected)
        self.update_selection()
    def selected(self):
        if self.view=="cards":return [n for n in self.names if n in self.card_selected]
        return [self.names[i] for i in self.listbox.curselection() if i<len(self.names)] if hasattr(self,"listbox") else []
    def make_cover(self,encoded,max_width=105,max_height=62):
        if not encoded:return None
        try:
            img=tk.PhotoImage(data=encoded,format="png",master=self)
            factor=max(1,math.ceil(img.width()/max_width),math.ceil(img.height()/max_height))
            return img.subsample(factor,factor) if factor>1 else img
        except (tk.TclError,TypeError):return None

    def profile_icon(self,group):
        chosen=self.manager.profile(group)["icon"] if group else "auto"
        return icon_key(group or "") if chosen=="auto" or chosen not in self.images else chosen

    def change_sort(self,index):
        self.group_sort=("name","recent","progress","used")[index]
        self.manager.set_preference("group_sort",self.group_sort)
        self.safely(self.apply_group_filter)

    def open_guide(self,url,parent):
        url=safe_guide_url(url)
        if not url:return
        try:
            if not webbrowser.open_new_tab(url):
                self.info(self.l("Enlace","Link"),url,parent)
        except Exception:
            self.info(self.l("Enlace","Link"),url,parent)

    def list_details(self,event):
        if not self.names:return
        idx=self.listbox.nearest(event.y)
        box=self.listbox.bbox(idx)
        if box and box[1]<=event.y<box[1]+box[3]:
            self.show_details(self.names[idx])
        return "break"

    def show_details(self,name=None):
        if not self.group:return
        group=self.group
        profile=self.manager.profile(group)
        names=[p.name for p in self.manager.builds(group)]
        if name not in names:
            selected=self.selected()
            name=selected[0] if selected and selected[0] in names else names[0] if names else ""
        width=min(790,self.winfo_screenwidth()-60)
        dlg=self.modal_window(self.l("Detalles de la build","Build details"),width)
        dlg.resizable(True,True)
        top=tk.Frame(dlg,bg=PANEL,padx=22,pady=18);top.pack(fill="x")
        cover_value=[profile["cover"]]
        cover_preview=tk.Label(top,bg=PANEL)
        cover_preview.pack(side="left",padx=(0,12))
        def refresh_cover():
            image=self.make_cover(cover_value[0]) or self.images.get(self.profile_icon(group),"")
            cover_preview.config(image=image);cover_preview.image=image
        refresh_cover()
        top_name=tk.Frame(top,bg=PANEL);top_name.pack(side="left",fill="x",expand=True)
        self.text(top_name,group,19,TEXT,PANEL,True,anchor="w",wraplength=width-130,justify="left").pack(fill="x")
        self.text(top_name,self.l("Guía, archivos y progreso personal","Guide, files and personal progress"),10,MUTED,PANEL,anchor="w").pack(fill="x",pady=(3,0))
        last=self.manager.recent_groups().get(group)
        if last:
            self.text(top_name,self.l("Última activación: ","Last activation: ")+datetime.fromtimestamp(last).strftime("%d/%m/%Y · %H:%M"),9,GOLD,PANEL,anchor="w").pack(fill="x",pady=(2,0))
        body=tk.Frame(dlg,bg=PANEL,padx=22);body.pack(fill="both",expand=True)
        self.style.configure("Details.TNotebook",background=PANEL,borderwidth=0)
        self.style.configure("Details.TNotebook.Tab",background=TILE,foreground=MUTED,padding=(17,11))
        self.style.map("Details.TNotebook.Tab",background=[("selected",SELECT)],foreground=[("selected",GOLD)])
        notebook=ttk.Notebook(body,style="Details.TNotebook");notebook.pack(fill="both",expand=True)
        overview=tk.Frame(notebook,bg=SIDE,padx=14,pady=12)
        items=tk.Frame(notebook,bg=SIDE,padx=14,pady=12)
        personal=tk.Frame(notebook,bg=SIDE,padx=14,pady=12)
        notebook.add(overview,text=self.l("Ficha y guía","Overview & guide"))
        notebook.add(items,text=self.l("Habilidades y equipo","Skills & gear"))
        notebook.add(personal,text=self.l("Mi progreso","My progress"))
        current=tk.StringVar(value=name)
        selector=tk.Frame(overview,bg=SIDE);selector.pack(fill="x",pady=(0,9))
        self.text(selector,self.l("Archivo","File"),10,MUTED,SIDE).pack(side="left",padx=(0,8))
        combo=ttk.Combobox(selector,values=names,textvariable=current,state="readonly" if names else "disabled")
        combo.pack(side="left",fill="x",expand=True)
        guide_bar=tk.Frame(overview,bg=SIDE);guide_bar.pack(side="bottom",fill="x",pady=(8,0))
        guide_label=self.text(guide_bar,"",9,MUTED,SIDE,anchor="w",justify="left",wraplength=width-260)
        guide_label.pack(side="left",fill="x",expand=True)
        guide_url=[""]
        guide_btn=self.button(guide_bar,self.l("↗ Abrir guía","↗ Open guide"),lambda:self.open_guide(guide_url[0],dlg),True)
        guide_btn.pack(side="right",padx=(8,0))
        def reader(parent):
            frame=tk.Frame(parent,bg=DEEP);frame.pack(fill="both",expand=True)
            widget=tk.Text(frame,bg=DEEP,fg=TEXT,insertbackground=TEXT,relief="flat",bd=0,wrap="word",height=11,width=45,padx=10,pady=8,font=("Segoe UI",10))
            scroll=ttk.Scrollbar(frame,orient="vertical",style="Slim.Vertical.TScrollbar",command=widget.yview)
            scroll.pack(side="right",fill="y");widget.pack(side="left",fill="both",expand=True)
            widget.configure(yscrollcommand=scroll.set,state="disabled")
            widget.tag_configure("heading",foreground=GOLD,font=("Segoe UI",12,"bold"),spacing1=7,spacing3=4)
            return widget
        overview_text=reader(overview);items_text=reader(items)
        manual=tk.StringVar(value=profile["guide"])
        tags=tk.StringVar(value=", ".join(profile["tags"]))
        icon_labels=[self.l("Automático","Automatic"),self.l("Ballesta","Crossbow"),self.l("Bastón","Staff"),self.l("Hacha","Axe"),self.l("Arco","Bow"),self.l("Puño","Fist"),self.l("Calavera","Skull"),self.l("Hoja","Leaf"),self.l("Dagas","Daggers"),self.l("Runa","Rune")]
        stage_labels=[self.l("Acto 1","Act 1"),self.l("Acto 2","Act 2"),self.l("Acto 3","Act 3"),self.l("Acto 4","Act 4"),self.l("Preparar endgame","Prepare endgame"),"Endgame"]
        checks=[tk.BooleanVar(value=stage in profile["progress"]) for stage in PROGRESS_STAGES]
        fields=tk.Frame(personal,bg=SIDE);fields.pack(fill="x")
        fields.columnconfigure(1,weight=1)
        fields.columnconfigure(3,weight=1)
        self.text(fields,self.l("Enlace de guía","Guide URL"),10,MUTED,SIDE).grid(row=0,column=0,sticky="w",padx=(0,9),pady=4)
        self.entry(fields,manual).grid(row=0,column=1,columnspan=3,sticky="ew",ipady=5,pady=4)
        self.text(fields,self.l("Etiquetas","Tags"),10,MUTED,SIDE).grid(row=1,column=0,sticky="w",padx=(0,9),pady=4)
        self.entry(fields,tags).grid(row=1,column=1,sticky="ew",ipady=5,pady=4)
        self.text(fields,self.l("Icono","Icon"),10,MUTED,SIDE).grid(row=1,column=2,padx=8)
        picker=ttk.Combobox(fields,values=icon_labels,state="readonly",width=14)
        picker.current(PROFILE_ICONS.index(profile["icon"]) if profile["icon"] in PROFILE_ICONS else 0)
        picker.grid(row=1,column=3,sticky="ew",pady=4)
        cover_controls=tk.Frame(personal,bg=SIDE);cover_controls.pack(fill="x",pady=(4,0))
        def choose_cover():
            path=filedialog.askopenfilename(parent=dlg,title=self.l("Elegir portada","Choose cover"),filetypes=[("PNG","*.png")])
            if not path:return
            try:
                with open(path,"rb") as f:raw=f.read(MAX_COVER+1)
                encoded=encode_cover(raw)
                if self.make_cover(encoded) is None:raise ValueError(self.l("El PNG no se puede abrir.","Cannot open PNG."))
                cover_value[0]=encoded;refresh_cover()
            except (OSError,ValueError) as exc:self.info(self.l("Portada","Cover"),str(exc),dlg)
        def remove_cover():
            cover_value[0]="";refresh_cover()
        self.button(cover_controls,self.l("Elegir portada PNG","Choose PNG cover"),choose_cover).pack(side="left")
        self.button(cover_controls,self.l("Quitar portada","Remove cover"),remove_cover).pack(side="left",padx=6)
        self.text(personal,self.l("Progreso manual","Manual progress"),10,GOLD,SIDE,True).pack(anchor="w",pady=(7,2))
        stages=tk.Frame(personal,bg=SIDE);stages.pack(fill="x")
        for i,(label,var) in enumerate(zip(stage_labels,checks)):
            b=tk.Checkbutton(stages,text=label,variable=var,bg=SIDE,fg=TEXT,selectcolor=DEEP,activebackground=SIDE,activeforeground=GOLD,anchor="w",highlightthickness=0)
            b.grid(row=i//3,column=i%3,sticky="w",padx=(0,14))
        local_progress=ttk.Progressbar(personal,style="Build.Horizontal.TProgressbar",maximum=100)
        local_progress.pack(fill="x",pady=(5,0))
        def update_local_progress(*args):
            local_progress.config(value=round(100*sum(v.get() for v in checks)/len(checks)))
        for var in checks:var.trace_add("write",update_local_progress)
        update_local_progress()
        self.text(personal,self.l("Mis notas","My notes"),10,GOLD,SIDE,True).pack(anchor="w",pady=(8,4))
        note_text=tk.Text(personal,bg=DEEP,fg=TEXT,insertbackground=TEXT,relief="flat",bd=0,wrap="word",height=4,width=45,padx=9,pady=6,font=("Segoe UI",10))
        note_text.insert("1.0",profile["notes"]);note_text.pack(fill="both",expand=True)
        self.text(personal,self.l("Las etiquetas se separan con comas. El enlace manual tiene prioridad.","Separate tags with commas. The manual link takes priority."),9,MUTED,SIDE).pack(anchor="w",pady=(5,0))
        def plain(value):
            if isinstance(value,str):return value[:12000].encode("utf-8","replace").decode("utf-8")
            if isinstance(value,(int,float)):return str(value)
            if isinstance(value,list):return ", ".join(str(x) for x in value[:10] if isinstance(x,(int,str)))[:500]
            return ""
        def line(widget,value,tag=None):
            widget.insert("end",value+"\n",tag or ())
        def skill_line(widget,entry,indent=""):
            value=entry if isinstance(entry,str) else entry.get("id","") if isinstance(entry,dict) else ""
            emblem=self.small_images.get(skill_icon_key(value if isinstance(value,str) else ""))
            if indent:widget.insert("end",indent)
            if emblem:widget.image_create("end",image=emblem,padx=5)
            widget.insert("end"," "+describe(entry)+"\n")
        def describe(entry):
            if isinstance(entry,str):return plain(entry)[:800]
            if not isinstance(entry,dict):return self.l("Entrada no reconocida","Unrecognized entry")
            value=plain(entry.get("id") or entry.get("inventory_id") or entry.get("name")) or "—"
            value=value[:800]
            interval=plain(entry.get("level_interval"))
            if interval:value+="  ·  "+self.l("Nivel ","Level ")+interval
            if entry.get("weapon_set") is not None:value+="  ·  "+self.l("Arma ","Weapon set ")+plain(entry.get("weapon_set"))
            for k in ("unique_name","additional_text"):
                if plain(entry.get(k)):value+="\n    "+plain(entry[k])[:800]
            return value
        def display():
            for widget in (overview_text,items_text):
                widget.config(state="normal");widget.delete("1.0","end")
            data={}
            if current.get():
                try:data=read_build(self.manager.build(group,current.get()))
                except (OSError,ValueError) as exc:line(overview_text,str(exc))
            else:line(overview_text,self.l("Importa un archivo .build para consultar su contenido.","Import a .build file to see its content."))
            if data:
                line(overview_text,plain(data.get("name")),"heading")
                issues=self.manager.analysis(group,current.get())[1]
                if issues:
                    line(overview_text,self.l("Advertencias de formato","Format warnings"),"heading")
                    for issue in issues[:20]:line(overview_text,issue)
                for k,es,en in (("author","Autor","Author"),("class","Clase","Class"),("ascendancy","Ascendencia","Ascendancy")):
                    if plain(data.get(k)):line(overview_text,self.l(es,en)+": "+plain(data[k]))
                line(overview_text,self.l("Descripción","Description"),"heading")
                line(overview_text,plain(data.get("description")) or self.l("No incluida en el archivo.","Not included in the file."))
                line(overview_text,self.l("Progresión por nivel","Level progression"),"heading")
                levels=build_levels(data)
                line(overview_text,self.l("Niveles indicados en el archivo: ","Levels specified in the file: ")+", ".join(map(str,levels)) if levels else self.l("No hay niveles explícitos.","No explicit levels."))
                for key,es,en in (("skills","Habilidades y soportes","Skills and supports"),("passives","Pasivas (identificadores del juego)","Passives (game IDs)"),("inventory_slots","Equipo","Gear")):
                    values=build_entries(data,key)
                    line(items_text,self.l(es,en)+f" · {len(values)}","heading")
                    for entry in values[:300]:
                        if key=="skills":skill_line(items_text,entry)
                        else:line(items_text,"• "+describe(entry))
                        if key=="skills" and isinstance(entry,dict):
                            supports=build_entries(entry,"support_skills")
                            for support in supports[:30]:skill_line(items_text,support,"    ↳ ")
                            if len(supports)>30:line(items_text,self.l("    … más soportes en el archivo.","    … more supports in the file."))
                    if len(values)>300:line(items_text,self.l("… más entradas en el archivo original.","… more entries in the original file."))
                    if not values:line(items_text,"—")
            else:line(items_text,self.l("No hay información disponible.","No information available."))
            guide_url[0]=safe_guide_url(manual.get()) or build_guide(data)
            guide_btn.config(state="normal" if guide_url[0] else "disabled")
            guide_label.config(text=(guide_url[0][:130]+("…" if len(guide_url[0])>130 else "")) or self.l("Añade un enlace en Mi progreso.","Add a link in My progress."))
            for widget in (overview_text,items_text):widget.config(state="disabled");widget.yview_moveto(0)
        combo.bind("<<ComboboxSelected>>",lambda e:display())
        def display_guide():
            # Reuse the current file only when opening a different guide.
            try:data=read_build(self.manager.build(group,current.get())) if current.get() else {}
            except (OSError,ValueError):data={}
            guide_url[0]=safe_guide_url(manual.get()) or build_guide(data)
            guide_btn.config(state="normal" if guide_url[0] else "disabled")
            guide_label.config(text=(guide_url[0][:130]+("…" if len(guide_url[0])>130 else "")) or self.l("Añade un enlace en Mi progreso.","Add a link in My progress."))
        notebook.bind("<<NotebookTabChanged>>",lambda e:display_guide() if notebook.index("current")==0 else None)
        def save():
            try:
                self.manager.save_profile(group,note_text.get("1.0","end-1c"),manual.get(),tags.get().split(","),PROFILE_ICONS[picker.current()],[s for s,v in zip(PROGRESS_STAGES,checks) if v.get()],cover=cover_value[0])
            except (OSError,ValueError) as exc:
                self.info(self.l("No se pudo guardar","Unable to save"),str(exc),dlg);return
            dlg.destroy();self.safely(self.apply_group_filter)
        footer=tk.Frame(dlg,bg=PANEL,padx=22,pady=12);footer.pack(fill="x",side="bottom",before=body)
        self.button(footer,self.l("Guardar cambios","Save changes"),save,True).pack(side="right")
        self.button(footer,self.l("Cerrar","Close"),dlg.destroy).pack(side="right",padx=8)
        display()
        if not names:notebook.select(personal)
        self.wait_modal(dlg,self)

    def change_file_sort(self,index):
        self.file_sort=("progression","name")[index]
        self.manager.set_preference("file_sort",self.file_sort)
        self.refresh_files()

    def need_group(self):
        if not self.group:
            self.add_group()
        return self.group

    def toolbox(self):
        dlg=self.modal_window(self.l("Herramientas","Tools"),min(680,self.winfo_screenwidth()-40))
        pane=tk.Frame(dlg,bg=PANEL,padx=22,pady=20);pane.pack(fill="both",expand=True)
        self.modal_heading(pane,self.l("Herramientas de builds","Build tools"),"⋯")
        def section(title,actions):
            self.text(pane,title,11,GOLD,PANEL,True).pack(anchor="w",pady=(8,5))
            grid=tk.Frame(pane,bg=PANEL);grid.pack(fill="x")
            for i,(label,action,needs_group) in enumerate(actions):
                def click(fn=action):
                    dlg.destroy();self.safely(fn)
                b=self.button(grid,label,click)
                if needs_group and not self.group:b.config(state="disabled")
                b.grid(row=i//2,column=i%2,sticky="ew",padx=(0,5),pady=3,ipady=3)
            for i in range(2):grid.columnconfigure(i,weight=1,uniform="tools")
        section(self.l("Build actual","Current build"),[
            (self.l("Asistente de juego","Game assistant"),self.show_assistant,True),
            (self.l("Modo compacto","Compact mode"),lambda:self.show_assistant(True),True),
            (self.l("Comparar variantes","Compare variants"),self.compare_dialog,True),
            (self.l("Restaurar build" if self.group and self.manager.is_archived(self.group) else "Archivar build","Restore build" if self.group and self.manager.is_archived(self.group) else "Archive build"),self.archive_current,True),
            (self.l("Exportar perfil completo","Export complete profile"),self.export_profile,True),
            (self.l("Importar desde enlace","Import from link"),self.guide_links,False)])
        section(self.l("Biblioteca y guías","Library and guides"),[
            (self.l("Buscar guías","Find guides"),self.search_guides,False),
            ("Path of Building",self.pob_dialog,False),
            (self.l("Importar perfil","Import profile"),self.import_profile,False),
            (self.l("Copia de seguridad","Full backup"),self.backup,False),
            (self.l("Crear instalador Windows","Create Windows installer"),self.installer_dialog,False),
            (self.l("Suscripciones oficiales","Official subscriptions"),lambda:self.open_guide(GUIDE_SITES["poe"],self),False)])
        self.button(pane,self.l("Cerrar","Close"),dlg.destroy).pack(anchor="e",pady=(14,0))
        self.wait_modal(dlg,self)

    def archive_current(self):
        if not self.group:return
        group=self.group
        restoring=self.manager.is_archived(group)
        if not restoring and not self.confirm(self.l("Archivar build","Archive build"),self.l("Se ocultará de la biblioteca normal, sin borrar archivos ni detener las copias activas. Podrás restaurarla desde Archivo.","Hide from the normal library without deleting files or changing active game copies. Restore it from Archive.")):return
        self.manager.archive_group(group,not restoring)
        self.favorite_only=False;self.archived_only=not restoring
        self.group=group
        self.refresh_groups();self.refresh()

    def export_profile(self):
        if not self.group:return
        filename=filedialog.asksaveasfilename(parent=self,defaultextension=".zip",initialfile=self.group.rsplit("/",1)[-1]+".poe2-profile.zip",filetypes=[("ZIP","*.zip")])
        if filename:
            self.safely(lambda:(self.manager.export_profile(self.group,filename),self.info(self.l("Perfil exportado","Profile exported"),self.l("Incluye los archivos de esta build, notas, portada, progreso, objetivos y enlaces.","Includes this build's files, notes, cover, progress, objectives and links."))))

    def import_profile(self):
        filename=filedialog.askopenfilename(parent=self,title=self.l("Importar perfil","Import profile"),filetypes=[("ZIP","*.zip")])
        if filename:
            def action():
                group=self.manager.import_profile(filename);self.select_group(group)
                self.info(self.l("Perfil importado","Profile imported"),self.l("Se ha creado una build independiente. No se ha sobrescrito ninguna de las existentes.","A separate build was created; existing builds were not overwritten."))
            self.safely(action)

    def compare_dialog(self):
        if not self.group:return
        group=self.group;names=[p.name for p in self.manager.sorted_builds(group)]
        if len(names)<2:return self.info(self.l("Comparar","Compare"),self.l("Importa al menos dos variantes de la misma build.","Import at least two variants of the same build."))
        dlg=self.modal_window(self.l("Comparación de variantes","Variant comparison"),min(850,self.winfo_screenwidth()-40))
        dlg.resizable(True,True)
        pane=tk.Frame(dlg,bg=PANEL,padx=22,pady=18);pane.pack(fill="both",expand=True)
        self.modal_heading(pane,self.l("Comparar variantes","Compare variants"),"↔")
        selectors=tk.Frame(pane,bg=PANEL);selectors.pack(fill="x",pady=(0,10))
        choices=[]
        for i,label in enumerate((self.l("Antes","Before"),self.l("Después","After"))):
            f=tk.Frame(selectors,bg=PANEL);f.pack(side="left",fill="x",expand=True,padx=(0,8))
            self.text(f,label,10,MUTED,PANEL).pack(anchor="w",pady=(0,4))
            combo=ttk.Combobox(f,values=names,state="readonly");combo.current(i);combo.pack(fill="x");choices.append(combo)
        footer=tk.Frame(pane,bg=PANEL);footer.pack(side="bottom",fill="x",pady=(10,0))
        self.button(footer,self.l("Cerrar","Close"),dlg.destroy).pack(side="right")
        host=tk.Frame(pane,bg=DEEP);host.pack(fill="both",expand=True)
        body=tk.Text(host,bg=DEEP,fg=TEXT,wrap="word",height=18,width=60,relief="flat",padx=12,pady=10)
        scrollbar=ttk.Scrollbar(host,orient="vertical",style="Slim.Vertical.TScrollbar",command=body.yview)
        scrollbar.pack(side="right",fill="y");body.pack(side="left",fill="both",expand=True);body.config(yscrollcommand=scrollbar.set)
        for tag,color in (("heading",GOLD),("added",GREEN),("removed",DANGER),("muted",MUTED)):body.tag_configure(tag,foreground=color)
        def compare(event=None):
            body.config(state="normal");body.delete("1.0","end")
            left,li=self.manager.analysis(group,choices[0].get());right,ri=self.manager.analysis(group,choices[1].get())
            if not left or not right:body.insert("end",self.l("No se pueden comparar archivos no reconocidos.","Unrecognized files cannot be compared."))
            else:
                if li or ri:body.insert("end",self.l("Hay advertencias de formato; la comparación es parcial.\n\n","Format warnings; comparison is partial.\n\n"),"muted")
                comparison=compare_variants(left,right)
                for key,es,en in (("skills","Habilidades","Skills"),("supports","Soportes","Supports"),("gear","Equipo","Gear"),("passives","Pasivas","Passives")):
                    diff=comparison[key]
                    body.insert("end",f"{self.l(es,en)}  ·  {diff['before']} → {diff['after']}\n","heading")
                    for direction,tag,symbol in (("added","added","+"),("removed","removed","−"),("changed","muted","~")):
                        rows=diff[direction]
                        for goal in rows[:120]:
                            extra=f" · {level_text(goal['interval'])}" if goal["interval"] is not None else ""
                            body.insert("end",f"{symbol} {goal['title']}{extra}\n",tag)
                        if len(rows)>120:body.insert("end",f"… {len(rows)-120}\n","muted")
                    if not any(diff[k] for k in ("added","removed","changed")):body.insert("end",self.l("Sin cambios\n","No changes\n"),"muted")
                    body.insert("end","\n")
            body.config(state="disabled")
        for combo in choices:combo.bind("<<ComboboxSelected>>",compare)
        self.button(footer,self.l("Comparar","Compare"),compare,True).pack(side="right",padx=8)
        compare();self.wait_modal(dlg,self)

    def show_assistant(self,compact=False):
        if not self.group:return
        group=self.group;names=[p.name for p in self.manager.sorted_builds(group)]
        if not names:return self.info(self.l("Asistente de juego","Game assistant"),self.l("Importa una build antes de abrir el asistente.","Import a build before opening the assistant."))
        selected=self.selected();name=selected[0] if selected and selected[0] in names else names[0]
        width=min(440 if compact else 760,self.winfo_screenwidth()-40)
        dlg=self.modal_window(self.l("Modo compacto","Compact mode") if compact else self.l("Asistente de juego","Game assistant"),width)
        dlg.resizable(True,True)
        if compact:dlg.transient("");dlg.attributes("-topmost",True)
        pane=tk.Frame(dlg,bg=PANEL,padx=15 if compact else 22,pady=14);pane.pack(fill="both",expand=True)
        self.text(pane,group,17,TEXT,PANEL,True,wraplength=width-45,justify="left").pack(anchor="w",pady=(0,7))
        current=tk.StringVar(value=name)
        select=ttk.Combobox(pane,values=names,textvariable=current,state="readonly");select.pack(fill="x",pady=(0,6))
        controls=tk.Frame(pane,bg=PANEL);controls.pack(fill="x",pady=(0,6))
        self.text(controls,self.l("Nivel","Level"),10,GOLD,PANEL).pack(side="left")
        level=tk.StringVar(value=str(self.manager.assistant_state(group)["level"]))
        spin=tk.Spinbox(controls,from_=1,to=100,width=4,textvariable=level,bg=DEEP,fg=TEXT,insertbackground=TEXT,buttonbackground=TILE,relief="flat")
        spin.pack(side="left",padx=6,ipady=5)
        pending=tk.BooleanVar(value=True)
        category=tk.StringVar(value="all")
        catlabels=[self.l("Todo","All"),self.l("Habilidades","Skills"),self.l("Soportes","Supports"),self.l("Equipo","Gear")]
        catkeys=("all","skills","supports","gear")
        catcombo=ttk.Combobox(controls,values=catlabels,state="readonly",width=10 if compact else 15);catcombo.current(0);catcombo.pack(side="right")
        stats=tk.Frame(pane,bg=PANEL);stats.pack(fill="x",pady=(0,6))
        count=self.text(stats,"",10,GOLD,PANEL);count.pack(side="left")
        bar=ttk.Progressbar(stats,style="Build.Horizontal.TProgressbar",maximum=100,length=80);bar.pack(side="left",padx=6)
        body=tk.Frame(pane,bg=DEEP);body.pack(fill="both",expand=True)
        self.style.configure("Goals.Treeview",background=DEEP,fieldbackground=DEEP,foreground=TEXT,rowheight=29,borderwidth=0,font=("Segoe UI",10))
        self.style.map("Goals.Treeview",background=[("selected",SELECT)],foreground=[("selected",GOLD)])
        self.style.configure("Goals.Treeview.Heading",background=TILE,foreground=MUTED,relief="flat")
        tree=ttk.Treeview(body,columns=("done","goal","levels"),show="headings",selectmode="browse",height=7 if compact else 10,style="Goals.Treeview")
        tree.heading("done",text="✓");tree.column("done",width=30,stretch=False,anchor="center")
        tree.heading("goal",text=self.l("Objetivo","Objective"));tree.column("goal",width=width-140,stretch=True)
        tree.heading("levels",text=self.l("Nivel","Level"));tree.column("levels",width=65,stretch=False,anchor="center")
        tree.tag_configure("done",foreground=GREEN)
        scroll=ttk.Scrollbar(body,orient="vertical",style="Slim.Vertical.TScrollbar",command=tree.yview)
        scroll.pack(side="right",fill="y");tree.pack(side="left",fill="both",expand=True);tree.config(yscrollcommand=scroll.set)
        note=tk.Text(pane,bg=DEEP,fg=MUTED,height=3 if compact else 4,wrap="word",relief="flat",padx=8,pady=6,font=("Segoe UI",9),state="disabled")
        note.pack(fill="x",pady=(6,0))
        buttons=tk.Frame(pane,bg=PANEL);buttons.pack(fill="x",pady=(8,0))
        topmost=tk.BooleanVar(value=compact)
        tk.Checkbutton(buttons,text=self.l("Siempre visible","Always on top"),variable=topmost,command=lambda:dlg.attributes("-topmost",topmost.get()),bg=PANEL,fg=TEXT,selectcolor=DEEP,activebackground=PANEL,activeforeground=GOLD).pack(side="left")
        self.button(buttons,self.l("Cerrar","Close"),dlg.destroy).pack(side="right")
        task_map={}
        def show_note(event=None):
            ids=tree.selection();goal=task_map.get(ids[0]) if ids else None
            note.config(state="normal");note.delete("1.0","end")
            if goal:note.insert("end",goal["id"]+("\n"+goal["note"] if goal["note"] else ""))
            else:note.insert("end",self.l("Selecciona un objetivo para ver la indicación. El seguimiento es manual.","Select an objective to see its note. Tracking is manual."))
            note.config(state="disabled")
        def refresh(event=None):
            try:value=max(1,min(100,int(level.get())))
            except ValueError:return
            level.set(str(value))
            try:goals,issues=self.manager.goals(group,current.get(),value)
            except (OSError,ValueError) as exc:self.info(self.l("Asistente","Assistant"),str(exc),dlg);return
            task_map.clear()
            children=tree.get_children()
            if children:tree.delete(*children)
            done=sum(g["done"] for g in goals)
            count.config(text=f"{done}/{len(goals)} "+self.l("objetivos","goals"));bar.config(value=100*done/len(goals) if goals else 0)
            for goal in goals:
                if pending.get() and goal["done"]:continue
                if category.get()!="all" and category.get()!=goal["category"]:continue
                if len(task_map)>=1200:break
                key=goal["key"];task_map[key]=goal
                kind={"skills":"H" if self.lang=="es" else "S","supports":"+","gear":"E" if self.lang=="es" else "G"}[goal["category"]]
                title=f"{kind}  {goal['title']}"
                tree.insert("","end",iid=key,values=("✓" if goal["done"] else "○",title,level_text(goal["interval"])),tags=("done",) if goal["done"] else ())
            show_note()
            if issues and not goals:
                note.config(state="normal");note.delete("1.0","end");note.insert("end","\n".join(issues[:6]));note.config(state="disabled")
        def set_level(event=None):
            try:self.manager.set_assistant_level(group,int(level.get()))
            except (OSError,ValueError):return
            refresh()
        def toggle(event=None):
            selected_goal=tree.selection()
            if not selected_goal:return
            try:self.manager.toggle_goal(group,current.get(),selected_goal[0]);refresh()
            except (ValueError,OSError) as exc:self.info(self.l("Asistente","Assistant"),str(exc),dlg)
        self.button(controls,self.l("Aplicar","Apply"),set_level).pack(side="left")
        tk.Checkbutton(pane,text=self.l("Solo pendientes","Pending only"),variable=pending,command=refresh,bg=PANEL,fg=TEXT,selectcolor=DEEP,activebackground=PANEL,activeforeground=GOLD).pack(anchor="w",before=body)
        self.button(buttons,self.l("Marcar / desmarcar","Toggle"),toggle,True).pack(side="right",padx=6)
        catcombo.bind("<<ComboboxSelected>>",lambda e:(category.set(catkeys[catcombo.current()]),refresh()))
        select.bind("<<ComboboxSelected>>",refresh)
        spin.bind("<Return>",set_level);spin.config(command=set_level)
        tree.bind("<<TreeviewSelect>>",show_note);tree.bind("<Double-Button-1>",toggle);tree.bind("<space>",toggle)
        refresh()
        if compact:
            self.center_modal(dlg,self);dlg.geometry(f"{width}x{min(560,dlg.winfo_screenheight()-70)}");dlg.lift()
        else:self.wait_modal(dlg,self)

    def search_guides(self):
        dlg=self.modal_window(self.l("Buscar guías","Find guides"),560)
        pane=tk.Frame(dlg,bg=PANEL,padx=22,pady=20);pane.pack(fill="both",expand=True)
        self.modal_heading(pane,self.l("Encontrar una guía","Find a guide"),"↗")
        query=tk.StringVar(value=self.group or "")
        self.text(pane,self.l("Clase, habilidad o build","Class, skill or build"),10,MUTED,PANEL).pack(anchor="w",pady=(0,4))
        entry=self.entry(pane,query);entry.pack(fill="x",ipady=8)
        for provider,label in (("mobalytics","Mobalytics"),("maxroll","Maxroll"),("poe",self.l("Suscripciones oficiales de PoE 2","Official PoE 2 subscriptions"))):
            self.button(pane,label+"  ↗",lambda p=provider:self.open_guide(guide_search_url(p,query.get()),dlg)).pack(fill="x",pady=(7,0))
        self.text(pane,self.l("Los resultados se abren en tu navegador. No se recopilan datos de tu cuenta.","Results open in your browser. No account data is collected."),10,MUTED,PANEL,wraplength=490,justify="left").pack(anchor="w",pady=9)
        self.button(pane,self.l("Vincular o importar enlace","Link or import URL"),lambda:(dlg.destroy(),self.guide_links()),True).pack(side="right",pady=5)
        self.wait_modal(dlg,self)

    def guide_links(self):
        group=self.need_group()
        if not group:return
        profile=self.manager.profile(group);integration=self.manager.integration(group)
        dlg=self.modal_window(self.l("Guías e importación","Guides and import"),min(680,self.winfo_screenwidth()-40))
        pane=tk.Frame(dlg,bg=PANEL,padx=22,pady=20);pane.pack(fill="both",expand=True)
        self.modal_heading(pane,self.l("Guía de la build","Build guide"),"↗",group)
        guide=tk.StringVar(value=profile["guide"]);direct=tk.StringVar(value=integration["remote"]);patch=tk.StringVar(value=integration["patch"])
        self.text(pane,self.l("Enlace a Mobalytics, Maxroll u otra guía","Mobalytics, Maxroll or guide URL"),10,MUTED,PANEL).pack(anchor="w")
        self.entry(pane,guide).pack(fill="x",ipady=7,pady=(5,7))
        row=tk.Frame(pane,bg=PANEL);row.pack(fill="x")
        def save_guide():
            url=guide.get().strip()
            if url and not safe_guide_url(url):raise ValueError(self.l("Enlace no válido.","Invalid URL."))
            p=self.manager.profile(group)
            self.manager.save_profile(group,p["notes"],url,p["tags"],p["icon"],p["progress"],p["cover"])
            self.manager.save_integration(group,patch=patch.get())
        def browse():
            try:save_guide();self.open_guide(guide.get(),dlg)
            except (ValueError,OSError) as exc:self.info(self.l("Guía","Guide"),str(exc),dlg)
        self.button(row,self.l("Abrir guía y descargar","Open guide and download"),browse,True).pack(side="left")
        def import_local():
            try:save_guide()
            except (ValueError,OSError) as exc:self.info(self.l("Guía","Guide"),str(exc),dlg);return
            dlg.destroy();self.select_group(group);self.import_files()
        self.button(row,self.l("Importar archivo descargado","Import downloaded file"),import_local).pack(side="left",padx=6)
        self.text(pane,self.l("Enlace HTTPS directo a .build o .zip","Direct HTTPS .build or .zip link"),10,MUTED,PANEL).pack(anchor="w",pady=(16,4))
        self.entry(pane,direct).pack(fill="x",ipady=7)
        status=self.text(pane,self.l("Las páginas de guías se abren en el navegador; los archivos directos se descargan aquí.","Guide pages open in the browser; direct files are downloaded here."),10,MUTED,PANEL,wraplength=610,justify="left",anchor="w")
        status.pack(fill="x",pady=7)
        controls=tk.Frame(pane,bg=PANEL);controls.pack(fill="x")
        busy=[False];results=queue.Queue()
        def start(check=False):
            if busy[0]:return
            link=direct.get().strip()
            if not direct_download_name(link):
                self.info(self.l("Enlace directo","Direct link"),self.l("Pega un enlace HTTPS que termine en .build o .zip. Una página de guía no es un archivo descargable.","Paste a direct HTTPS link ending in .build or .zip. A guide page is not a downloadable file."),dlg);return
            if check and (integration["remote"]!=link or not integration["remote_hash"]):
                status.config(text=self.l("Primero importa este archivo para guardar su referencia.","Import this file first to save its baseline."));return
            busy[0]=True;status.config(text=self.l("Consultando archivo remoto…","Checking remote file…"),fg=GOLD)
            def worker():
                try:results.put((True,download_guide_file(link)))
                except Exception as exc:results.put((False,str(exc)))
            threading.Thread(target=worker,daemon=True).start()
            def poll():
                try:success,result=results.get_nowait()
                except queue.Empty:
                    dlg.after(150,poll);return
                busy[0]=False
                if not success:status.config(text=str(result),fg=DANGER);return
                filename,raw,digest=result
                if check:
                    same=digest==integration["remote_hash"]
                    status.config(text=self.l("El archivo remoto no ha cambiado.","The remote file is unchanged.") if same else self.l("El archivo remoto es diferente. Revisa la guía antes de importar la nueva versión.","Remote file differs. Review the guide before importing the newer file."),fg=GREEN if same else GOLD)
                    return
                try:
                    save_guide()
                    with tempfile.TemporaryDirectory(prefix="PoE2Download-") as tmp:
                        path=Path(tmp)/filename;path.write_bytes(raw)
                        imported=self.manager.import_files(group,[path])
                    integration.update(self.manager.save_integration(group,remote=link,remote_hash=digest,reviewed=datetime.now().isoformat(timespec="seconds")))
                    self.select_group(group);status.config(text=self.l(f"{len(imported)} nuevos archivos importados. Los duplicados se conservan una sola vez.",f"{len(imported)} new files imported. Duplicate content is stored once."),fg=GREEN)
                    update_review()
                except Exception as exc:status.config(text=str(exc),fg=DANGER)
            dlg.after(150,poll)
        self.button(controls,self.l("Descargar e importar","Download and import"),start,True).pack(side="left")
        self.button(controls,self.l("Comprobar cambios","Check changes"),lambda:start(True)).pack(side="left",padx=7)
        meta=tk.Frame(pane,bg=PANEL);meta.pack(fill="x",pady=(15,5))
        self.text(meta,self.l("Parche (manual)","Patch (manual)"),10,MUTED,PANEL).pack(side="left")
        self.entry(meta,patch).pack(side="left",fill="x",expand=True,ipady=5,padx=6)
        review=self.text(pane,"",10,MUTED,PANEL,wraplength=610,anchor="w");review.pack(fill="x")
        def update_review():
            stamp=integration.get("reviewed","")
            review.config(text=self.l("Última revisión: ","Last reviewed: ")+(stamp[:10] if stamp else self.l("No registrada","Not recorded")))
        update_review()
        def reviewed():
            try:save_guide();integration.update(self.manager.save_integration(group,reviewed=datetime.now().isoformat(timespec="seconds")));update_review()
            except (ValueError,OSError) as exc:self.info(self.l("Guía","Guide"),str(exc),dlg)
        footer=tk.Frame(pane,bg=PANEL);footer.pack(fill="x",pady=(12,0))
        self.button(footer,self.l("Marcar revisada","Mark reviewed"),reviewed).pack(side="left")
        def done():
            try:save_guide()
            except (ValueError,OSError) as exc:self.info(self.l("Guía","Guide"),str(exc),dlg);return
            dlg.destroy();self.refresh()
        self.button(footer,self.l("Guardar y cerrar","Save & close"),done,True).pack(side="right")
        self.wait_modal(dlg,self)

    def pob_dialog(self):
        group=self.need_group()
        if not group:return
        dlg=self.modal_window("Path of Building",610)
        pane=tk.Frame(dlg,bg=PANEL,padx=22,pady=18);pane.pack(fill="both",expand=True)
        self.modal_heading(pane,"Path of Building","↗",group)
        self.text(pane,self.l("Código o enlace de PoB 2","PoB 2 code or link"),10,MUTED,PANEL).pack(anchor="w")
        code=tk.Text(pane,bg=DEEP,fg=TEXT,height=5,width=45,wrap="word",relief="flat",padx=8,pady=6)
        code.pack(fill="x",pady=5);code.insert("1.0",self.manager.integration(group)["pob"])
        path=tk.StringVar(value=self.manager.preference("pob_exe",""))
        self.text(pane,self.l("Ejecutable de Path of Building 2","Path of Building 2 executable"),10,MUTED,PANEL).pack(anchor="w",pady=(9,4))
        row=tk.Frame(pane,bg=PANEL);row.pack(fill="x")
        self.entry(row,path).pack(side="left",fill="x",expand=True,ipady=5)
        def choose():
            value=filedialog.askopenfilename(parent=dlg,filetypes=[("EXE","*.exe")])
            if value:path.set(value);self.manager.set_preference("pob_exe",value)
        self.button(row,self.l("Elegir","Browse"),choose).pack(side="right",padx=(6,0))
        def save():
            value=code.get("1.0","end-1c").strip();self.manager.save_integration(group,pob=value);self.manager.set_preference("pob_exe",path.get());return value
        def copy_code():
            value=save()
            if value:self.clipboard_clear();self.clipboard_append(value)
        def open_pob():
            value=save()
            if path.get() and Path(path.get()).is_file():
                try:
                    if value:self.clipboard_clear();self.clipboard_append(value)
                    subprocess.Popen([path.get()],cwd=str(Path(path.get()).parent))
                except OSError as exc:self.info("Path of Building",str(exc),dlg)
            else:self.open_guide(GUIDE_SITES["pob"],dlg)
        controls=tk.Frame(pane,bg=PANEL);controls.pack(fill="x",pady=7)
        self.button(controls,self.l("Copiar código","Copy code"),copy_code).pack(side="left")
        self.button(controls,self.l("Abrir PoB 2","Open PoB 2"),open_pob,True).pack(side="left",padx=6)
        self.button(controls,self.l("Abrir enlace","Open link"),lambda:self.open_guide(save(),dlg)).pack(side="left")
        self.text(pane,self.l("Importa el código en PoB 2 y usa su exportación al Build Planner. Después importa el .build aquí. No se convierte XML ni se calculan estadísticas de PoB.","Import the code in PoB 2 and use its Build Planner export; then import the .build here. XML is not converted and PoB stats are not calculated."),10,MUTED,PANEL,wraplength=550,justify="left").pack(anchor="w",pady=8)
        footer=tk.Frame(pane,bg=PANEL);footer.pack(fill="x")
        self.button(footer,self.l("Importar .build exportado","Import exported .build"),lambda:(save(),dlg.destroy(),self.select_group(group),self.import_files())).pack(side="left")
        self.button(footer,self.l("Guardar","Save"),lambda:(save(),dlg.destroy()),True).pack(side="right")
        self.wait_modal(dlg,self)

    def installer_dialog(self):
        compiler=find_iscc()
        if not compiler:
            if not self.confirm(self.l("Instalador de Windows","Windows installer"),self.l("Necesitas Inno Setup 6 para generar un instalador. ¿Buscar ISCC.exe instalado?","Inno Setup 6 is required to build the installer. Locate ISCC.exe?")):
                return
            compiler=filedialog.askopenfilename(parent=self,title="ISCC.exe",filetypes=[("ISCC","ISCC.exe")])
            if not compiler:
                self.open_guide("https://jrsoftware.org/isinfo.php",self);return
        output=filedialog.askdirectory(parent=self,title=self.l("Carpeta del instalador","Installer output folder"))
        if not output:return
        dlg=self.modal_window(self.l("Crear instalador","Create installer"),520)
        pane=tk.Frame(dlg,bg=PANEL,padx=22,pady=20);pane.pack(fill="both",expand=True)
        self.modal_heading(pane,self.l("Creando instalador","Building installer"),"↓")
        status=self.text(pane,self.l("Preparando el instalador de Windows…","Preparing Windows installer…"),10,MUTED,PANEL,wraplength=460,justify="left")
        status.pack(fill="x",pady=5)
        progress=ttk.Progressbar(pane,mode="indeterminate",style="Build.Horizontal.TProgressbar");progress.pack(fill="x",pady=7);progress.start(15)
        result=queue.Queue();logs=[];finished=[False]
        close=self.button(pane,self.l("Cerrar","Close"),dlg.destroy);close.pack(anchor="e",pady=(10,0));close.config(state="disabled")
        dlg.protocol("WM_DELETE_WINDOW",lambda:dlg.destroy() if finished[0] else None);dlg.bind("<Escape>",lambda e:None)
        def worker():
            try:result.put((True,str(build_installer(self.install_dir,output,compiler,logs.append))))
            except Exception as exc:result.put((False,str(exc)))
        threading.Thread(target=worker,daemon=True).start()
        def poll():
            try:ok,value=result.get_nowait()
            except queue.Empty:dlg.after(150,poll);return
            progress.stop();progress.config(mode="determinate",value=100 if ok else 0)
            finished[0]=True;close.config(state="normal")
            status.config(text=value,fg=GREEN if ok else DANGER)
            if ok:self.button(pane,self.l("Abrir carpeta","Open folder"),lambda:self.open_path(output),True).pack(anchor="w",pady=6)
            elif logs:self.button(pane,self.l("Ver diagnóstico","View diagnostic"),lambda:self.info(self.l("Diagnóstico","Diagnostic"),logs[-1][-3000:],dlg)).pack(anchor="w",pady=6)
        dlg.after(100,poll);self.wait_modal(dlg,self)

    def add_group(self):
        name=self.ask_name(self.l("Crear build","Create build"),self.l("Nombre de la build:\nEj.: Mercenario de granadas","Build name:\ne.g. Grenade Mercenary"),parent=self)
        if name:self.safely(lambda:self.select_group(self.manager.add_group(name.strip())))
    def rename_group(self):
        if not self.group:return
        name=self.ask_name(self.l("Renombrar build","Rename build"),self.l("Nuevo nombre:","New name:"),initialvalue=self.group.rsplit("/",1)[-1],parent=self)
        if name:self.safely(lambda:self.select_group(self.manager.rename_group(self.group,name)))
    def remove_group(self):
        if not self.group:return
        if not self.confirm(self.l("Eliminar build","Delete build"),self.l(f"¿Mover '{self.group}' y todos sus archivos y subcarpetas a la papelera? Las copias activas se conservan hasta desactivar.",f"Move '{self.group}' and all its files and subfolders to the app trash? Active copies remain until deactivated."),parent=self):return
        def action():
            self.manager.remove_group(self.group)
            groups=self.manager.filtered_groups();self.select_group(groups[0] if groups else None)
        self.safely(action)
    def move_selected(self):
        names=self.selected()
        if not names:return self.info(self.l("Mover","Move"),self.l("Selecciona al menos un archivo.","Select at least one file."))
        targets=[g for g in self.manager.groups() if g!=self.group]
        if not targets:return self.info(self.l("Mover","Move"),self.l("Crea otra build primero.","Create another build first."))
        dialog=self.modal_window(self.l("Mover archivos","Move files"),460)
        dialog.resizable(True,True)
        self.text(dialog,self.l("Selecciona el destino","Select destination"),17,TEXT,PANEL,True).pack(anchor="w",padx=20,pady=(18,10))
        items=tk.Listbox(dialog,bg=DEEP,fg=TEXT,selectbackground=SELECT,selectforeground=GOLD,exportselection=False,relief="flat",bd=0,highlightthickness=1,highlightbackground=BORDER,height=9);items.pack(fill="both",expand=True,padx=15)
        for group in targets:items.insert("end",group)
        def move():
            if not items.curselection():return
            target=targets[items.curselection()[0]]
            moved=[];errors=[]
            for name in names:
                try:self.manager.move_build(self.group,name,target);moved.append(name)
                except (ValueError,OSError) as exc:errors.append(f"{name}: {exc}")
            dialog.destroy();self.refresh()
            self.info(self.l("Mover","Move"),self.l(f"{len(moved)} archivos movidos.",f"{len(moved)} files moved.")+("\n"+"\n".join(errors) if errors else ""))
        move_footer=tk.Frame(dialog,bg=PANEL,padx=16,pady=12);move_footer.pack(fill="x")
        self.button(move_footer,self.l("Mover","Move"),lambda:self.safely(move),True).pack(side="right")
        self.button(move_footer,self.l("Cancelar","Cancel"),dialog.destroy).pack(side="right",padx=8)
        self.wait_modal(dialog,self)
    def show_duplicates(self):
        names=self.selected()
        if len(names)!=1:return self.info(self.l("Duplicados","Duplicates"),self.l("Selecciona un solo archivo.","Select exactly one file."))
        def action():
            same=self.manager.library_duplicates(self.group,names[0])
            self.info(self.l("Duplicados","Duplicates"),self.l("Copias idénticas:\n","Identical copies:\n")+"\n".join(f"{g} / {n}" for g,n in same) if same else self.l("No hay otra copia idéntica en la biblioteca.","No identical copy in the library."))
        self.safely(action)
    def import_paths(self,files):
        if not self.group:return
        try:paths=self.manager.import_files(self.group,files)
        finally:self.refresh()
        self.info(self.l("Importación","Import"),self.l(f"{len(paths)} archivos importados.\n{len(self.manager.last_duplicates)} duplicados omitidos.",f"{len(paths)} files imported.\n{len(self.manager.last_duplicates)} duplicates skipped."))
    def import_files(self):
        if not self.group:return
        files=filedialog.askopenfilenames(parent=self,title=self.l("Importar archivos","Import files"),filetypes=[(self.l("Builds y ZIP","Builds and ZIP"),"*.build *.zip"),(self.l("Todos","All"),"*.*")])
        if files:self.safely(lambda:self.import_paths(files))
    def import_existing(self):
        if not self.group or not self.ensure_game():return
        def action():
            paths=self.manager.existing_builds()
            if not paths:return self.info(self.l("Importar existentes","Import existing"),self.l("No hay archivos externos en BuildPlanner.","No external files in BuildPlanner."))
            dialog=self.modal_window(self.l("Importar existentes","Import existing"),650)
            dialog.resizable(True,True)
            self.text(dialog,self.l("Archivos externos detectados","External files detected"),17,GOLD,PANEL,True).pack(anchor="w",padx=18,pady=(15,5))
            self.text(dialog,self.l("Destino: ","Destination: ")+self.group,10,MUTED,PANEL).pack(anchor="w",padx=18,pady=(0,10))
            frame=tk.Frame(dialog,bg=PANEL);frame.pack(fill="both",expand=True,padx=18)
            scroll=ttk.Scrollbar(frame,orient="vertical");scroll.pack(side="right",fill="y")
            items=tk.Listbox(frame,bg=DEEP,fg=TEXT,selectmode="extended",selectbackground=SELECT,exportselection=False,yscrollcommand=scroll.set);items.pack(fill="both",expand=True);scroll.config(command=items.yview)
            for path in paths:items.insert("end",path.name)
            items.selection_set(0,"end");archive=tk.BooleanVar(value=False)
            tk.Checkbutton(dialog,text=self.l("Retirar originales del juego después de guardar un respaldo","Remove originals from game after making a backup"),variable=archive,bg=PANEL,fg=TEXT,selectcolor=SIDE,activebackground=PANEL,activeforeground=TEXT,anchor="w").pack(fill="x",padx=18,pady=(10,2))
            self.text(dialog,self.l("Si no marcas esta opción, se conservan los originales.","If unchecked, originals stay in BuildPlanner."),10,MUTED,PANEL).pack(anchor="w",padx=18)
            def do_import():
                names=[paths[i].name for i in items.curselection()]
                if not names:return
                if archive.get() and not self.confirm(self.l("Confirmar respaldo","Confirm backup"),self.l(f"¿Respaldar y retirar {len(names)} archivos del juego? Solo se retirarán tras verificar el contenido.",f"Back up and remove {len(names)} game files? Only verified copies will be removed."),parent=dialog):return
                def run():
                    try: imported,archived,folder=self.manager.import_existing(self.group,names,archive.get())
                    finally:self.refresh()
                    dialog.destroy()
                    self.info(self.l("Importación","Import"),self.l(f"{len(imported)} nuevos, {len(self.manager.last_duplicates)} duplicados omitidos, {len(archived)} respaldados.",f"{len(imported)} new, {len(self.manager.last_duplicates)} duplicates skipped, {len(archived)} backed up.")+(f"\n{folder}" if folder else ""))
                self.safely(run)
            import_footer=tk.Frame(dialog,bg=PANEL,padx=18,pady=12);import_footer.pack(fill="x")
            self.button(import_footer,self.l("Importar selección","Import selection"),do_import,True).pack(side="right")
            self.button(import_footer,self.l("Cancelar","Cancel"),dialog.destroy).pack(side="right",padx=8)
            self.wait_modal(dialog,self)
        self.safely(action)
    def ensure_game(self):
        if not self.manager.game.is_dir():
            self.info(self.l("Carpeta no encontrada","Folder not found"),self.l("Selecciona BuildPlanner en Configuración.","Select BuildPlanner in Settings."),parent=self);self.settings()
        return self.manager.game.is_dir()
    def activate(self,all_group):
        names=self.all_names if all_group else self.selected()
        if not names:return self.info(self.l("Activar","Activate"),self.l("Selecciona al menos un archivo.","Select at least one file."))
        if not self.ensure_game():return
        warnings=[n for n in names if self.manager.analysis(self.group,n)[1]]
        if warnings and not self.confirm(self.l("Revisar formato","Check format"),self.l("Estos archivos tienen posibles incompatibilidades:\n","These files may be incompatible:\n")+"\n".join(warnings)+self.l("\n\n¿Activarlos igualmente?","\n\nActivate anyway?")):return
        def action():
            preserved=self.manager.activate(self.group,names);self.refresh_groups();self.refresh()
            n=len(names)-len(self.manager.last_activation_skipped)
            msg=self.l(f"{n} copias nuevas activadas. Abre el árbol de pasivas (P).",f"{n} new copies activated. Open the passive skill tree (P).")
            if self.manager.last_activation_skipped:msg+=self.l("\n\nNo se han duplicado: ","\n\nDuplicates skipped: ")+", ".join(self.manager.last_activation_skipped)
            if preserved:msg+=self.l("\n\nSe han conservado archivos modificados: ","\n\nModified files preserved: ")+", ".join(preserved)
            self.info(self.l("Activación","Activation"),msg)
        self.safely(action)
    def deactivate(self):
        def action():
            preserved=self.manager.deactivate();self.refresh()
            if preserved:self.info(self.l("Archivos conservados","Files preserved"),self.l("Se conservaron los archivos modificados: ","Modified files were preserved: ")+", ".join(preserved))
        self.safely(action)
    def rename(self):
        names=self.selected()
        if len(names)!=1:return self.info(self.l("Renombrar","Rename"),self.l("Selecciona un solo archivo.","Select exactly one file."))
        new=self.ask_name(self.l("Renombrar","Rename"),self.l("Nuevo nombre:","New name:"),initialvalue=Path(names[0]).stem,parent=self)
        if new:self.safely(lambda:(self.manager.rename(self.group,names[0],new),self.refresh()))
    def remove(self):
        names=self.selected()
        if not names:return
        if self.confirm(self.l("Eliminar","Delete"),self.l(f"¿Mover {len(names)} archivos a la papelera? Las copias activas no se modifican hasta desactivar.",f"Move {len(names)} files to the app trash? Active copies remain until deactivated."),parent=self):
            self.safely(lambda:([self.manager.remove(self.group,n) for n in names],self.refresh()))
    def choose_game(self,parent):
        path=filedialog.askdirectory(parent=parent,title=self.l("Selecciona BuildPlanner","Select BuildPlanner"),initialdir=str(self.manager.game if self.manager.game.exists() else Path.home()))
        if path:
            try:self.manager.set_game(path);self.refresh();return True
            except (ValueError,OSError) as exc:self.info(self.l("Ruta no válida","Invalid path"),str(exc),parent)
        return False

    def start_cleanup(self):
        if self.cleanup_running:return
        self.cleanup_running=True
        def worker():
            try:result=clean_generated_files(self.install_dir)
            except Exception as exc:result=([],0,[str(exc)])
            self.cleanup_results.put(result)
        threading.Thread(target=worker,daemon=True).start()
        self.after(200,self.poll_cleanup)

    def poll_cleanup(self):
        try:self.last_cleanup=self.cleanup_results.get_nowait()
        except queue.Empty:
            self.after(200,self.poll_cleanup);return
        self.cleanup_running=False

    def settings(self):
        dlg=self.modal_window(self.l("Configuración","Settings"),min(580,self.winfo_screenwidth()-40))
        final_row=tk.Frame(dlg,bg=PANEL,padx=20,pady=12);final_row.pack(side="bottom",fill="x")
        tk.Frame(dlg,bg=BORDER,height=1).pack(side="bottom",fill="x")
        settings_host=tk.Frame(dlg,bg=PANEL);settings_host.pack(fill="both",expand=True)
        settings_canvas=tk.Canvas(settings_host,bg=PANEL,highlightthickness=0,height=min(465,self.winfo_screenheight()-180),width=540)
        settings_scroll=ttk.Scrollbar(settings_host,orient="vertical",style="Slim.Vertical.TScrollbar",command=settings_canvas.yview)
        settings_canvas.pack(side="left",fill="both",expand=True)
        settings_canvas.config(yscrollcommand=lambda a,b:self.autoscroll(settings_scroll,a,b,settings_canvas))
        content=tk.Frame(settings_canvas,bg=PANEL,padx=22,pady=20)
        settings_window=settings_canvas.create_window((0,0),window=content,anchor="nw")
        content.bind("<Configure>",lambda e:settings_canvas.configure(scrollregion=settings_canvas.bbox("all")))
        settings_canvas.bind("<Configure>",lambda e:settings_canvas.itemconfigure(settings_window,width=e.width))
        settings_canvas.bind("<MouseWheel>",lambda e:settings_canvas.yview_scroll(-int(e.delta/120),"units"))
        self.modal_heading(content,self.l("Configuración","Settings"),"⚙")
        self.text(content,"BuildPlanner",11,GOLD,PANEL,True).pack(anchor="w",pady=(16,4))
        path_label=self.text(content,str(self.manager.game),10,MUTED,PANEL,wraplength=485,justify="left",anchor="w")
        path_label.pack(fill="x")
        def choose():
            if self.choose_game(dlg):path_label.config(text=str(self.manager.game))
        self.button(content,self.l("Cambiar carpeta","Change folder"),choose).pack(anchor="w",pady=(7,0))
        self.text(content,self.l("Tema de color","Color theme"),11,GOLD,PANEL,True).pack(anchor="w",pady=(18,7))
        colors=tk.Frame(content,bg=PANEL);colors.pack(fill="x")
        choices=(self.l("Dorado","Gold"),self.l("Esmeralda","Emerald"),self.l("Violeta","Violet"),self.l("Carmesí","Crimson"))
        def set_theme(theme):
            self.theme=theme;self.manager.set_preference("theme",theme)
            dlg.destroy();apply_palette(theme);self.configure_styles();self.render()
        for theme,label in zip(THEMES,choices):
            b=tk.Button(colors,text=("✓ " if self.theme==theme else "")+label,fg=BG,bg=PALETTES[theme][0],activebackground=PALETTES[theme][2],relief="flat",padx=9,pady=8,command=lambda t=theme:set_theme(t))
            b.pack(side="left",fill="x",expand=True,padx=(0,4))
        self.text(content,self.l("Almacenamiento","Storage"),11,GOLD,PANEL,True).pack(anchor="w",pady=(18,4))
        self.text(content,self.l("Los archivos de compilación se limpian automáticamente. Las copias únicas de recuperación no se borran.","Compiler files are cleaned automatically. Unique recovery copies are not deleted."),10,MUTED,PANEL,wraplength=480,justify="left").pack(anchor="w")
        if self.last_cleanup:
            paths,size,errors=self.last_cleanup
            self.text(content,self.l(f"Última limpieza: {len(paths)} elementos · {size/1048576:.1f} MB",f"Last cleanup: {len(paths)} items · {size/1048576:.1f} MB"),10,GREEN,PANEL).pack(anchor="w",pady=4)
        def clean():
            if self.cleanup_running:
                self.info(self.l("Limpieza","Cleanup"),self.l("La limpieza automática está en curso. Inténtalo en un momento.","Automatic cleanup is running. Try again shortly."),dlg);return
            try:candidates=self.manager.redundant_archives()
            except OSError as exc:self.info(self.l("Limpieza","Cleanup"),str(exc),dlg);return
            n=len(candidates)
            msg=self.l(f"Se retirarán archivos de compilación identificados y {n} copias de .build idénticas a archivos que siguen en tu biblioteca. No se borrarán los respaldos de restablecimiento ni builds únicas. ¿Continuar?",f"Remove identified compiler artifacts and {n} identical archived .build copies that remain in your library? Reset backups and unique builds will be kept.")
            if not self.confirm(self.l("Limpiar archivos","Clean files"),msg,dlg):return
            try:
                if getattr(sys,"frozen",False):
                    paths,size,errors=clean_generated_files(self.install_dir)
                else:paths,size,errors=[],0,[]
                archived,archive_size=self.manager.clean_redundant_archives()
                self.last_cleanup=(paths,size,errors)
                text=self.l(f"Retirados: {len(paths)+len(archived)} elementos.\nEspacio liberado: {(size+archive_size)/1048576:.2f} MB.",f"Removed: {len(paths)+len(archived)} items.\nSpace freed: {(size+archive_size)/1048576:.2f} MB.")
                if errors:text+="\n"+self.l("Algunos archivos bloqueados no se han podido retirar.","Some locked files could not be removed.")
                self.info(self.l("Limpieza completada","Cleanup complete"),text,dlg)
            except (OSError,ValueError) as exc:self.info(self.l("Limpieza","Cleanup"),str(exc),dlg)
        self.button(content,self.l("Limpiar archivos innecesarios","Clean unnecessary files"),clean,True).pack(anchor="w",pady=(8,0))
        self.button(content,self.l("Abrir datos de la app","Open app data"),lambda:self.open_path(self.manager.base)).pack(anchor="w",pady=(6,0))
        uninstall_btn=self.button(final_row,self.l("Desinstalar y borrar datos","Uninstall and erase data"),lambda:self.uninstall(dlg))
        uninstall_btn.config(bg="#542D32",fg="#FFD1D1",activebackground="#743E44",activeforeground="#FFFFFF")
        uninstall_btn.pack(side="left")
        self.button(final_row,self.l("Cerrar","Close"),dlg.destroy).pack(side="right")
        def bind_scroll(widget):
            if widget is not settings_canvas:widget.bind("<MouseWheel>",lambda e:settings_canvas.yview_scroll(-int(e.delta/120),"units"),add="+")
            for child in widget.winfo_children():bind_scroll(child)
        bind_scroll(content)
        self.wait_modal(dlg,self)

    def uninstall(self,parent):
        title=self.l("Desinstalar Build Manager","Uninstall Build Manager")
        if self.cleanup_running or self.update_state in ("checking","launching"):
            self.info(title,self.l("Espera a que termine la comprobación o limpieza en curso.","Wait for the current check or cleanup to finish."),parent);return
        worker=self.install_dir/"manager.py"
        py=shutil.which("py");python=shutil.which("python")
        command=[py,"-3"] if py else [python] if python else []
        if os.name!="nt" or not getattr(sys,"frozen",False) or not command or not worker.is_file():
            self.info(title,self.l("Abre el EXE instalado con Python disponible para desinstalarlo.","Open the installed EXE with Python available to uninstall it."),parent);return
        msg=self.l("Se eliminarán el ejecutable, los archivos del gestor, todas tus builds guardadas, notas, portadas, configuración, papelera y respaldos internos. También se retirarán las copias activadas por el gestor si no han cambiado. No se desinstala PoE 2, no se borran builds externas ni los ZIP exportados manualmente. Esta acción es irreversible.",
                   "The executable, app files, all saved builds, notes, covers, settings, trash and internal backups will be removed. Unmodified game copies created by the manager will also be removed. PoE 2, external builds and your manually exported ZIPs are not deleted. This cannot be undone.")
        if not self.confirm(title,msg,parent):return
        expected=self.l("DESINSTALAR","UNINSTALL")
        verify=self.modal_window(title,470,parent)
        pane=tk.Frame(verify,bg=PANEL,padx=22,pady=20);pane.pack(fill="both",expand=True)
        self.text(pane,self.l("Borrado definitivo","Permanent deletion"),18,TEXT,PANEL,True).pack(anchor="w")
        self.text(pane,self.l("Escribe DESINSTALAR para confirmar.","Type UNINSTALL to confirm."),11,MUTED,PANEL).pack(anchor="w",pady=(10,5))
        value=tk.StringVar();entry=self.entry(pane,value);entry.pack(fill="x",ipady=7)
        row=tk.Frame(pane,bg=PANEL);row.pack(fill="x",pady=(16,0))
        confirmed=[False]
        def confirm_delete():
            if value.get()==expected:confirmed[0]=True;verify.destroy()
        button=self.button(row,self.l("Desinstalar","Uninstall"),confirm_delete)
        button.config(bg="#542D32",fg="#FFD1D1",activebackground="#743E44",state="disabled")
        button.pack(side="right")
        self.button(row,self.l("Cancelar","Cancel"),verify.destroy).pack(side="right",padx=8)
        value.trace_add("write",lambda *a:button.config(state="normal" if value.get()==expected else "disabled"))
        verify._initial_focus=entry;verify.bind("<Return>",lambda e:confirm_delete())
        self.wait_modal(verify,parent)
        if not confirmed[0]:return
        stage=None
        env={k:v for k,v in os.environ.items() if not k.startswith("_PYI_") and k not in ("_MEIPASS2","PYTHONHOME","PYTHONPATH")}
        env["PYINSTALLER_RESET_ENVIRONMENT"]="1"
        try:
            stage=Path(tempfile.mkdtemp(prefix="PoE2Uninstall-"))
            (stage/".poe2-uninstall-worker").write_text("PoE2BuildManager",encoding="ascii")
            helper=stage/"uninstall_worker.py";shutil.copy2(worker,helper)
            import ctypes
            ctypes.windll.kernel32.SetDllDirectoryW(None)
            try:
                subprocess.Popen(command+[str(helper),"--uninstall",str(self.install_dir),str(self.manager.base),str(os.getpid())],cwd=stage.parent,env=env,creationflags=subprocess.CREATE_NEW_CONSOLE)
            finally:ctypes.windll.kernel32.SetDllDirectoryW(str(sys._MEIPASS))
        except OSError as exc:
            if stage:shutil.rmtree(stage,ignore_errors=True)
            self.info(title,str(exc),parent);return
        self.destroy()

    def backup(self):
        from datetime import date
        dest=filedialog.asksaveasfilename(parent=self,defaultextension=".zip",initialfile=f"PoE2-builds-{date.today()}.zip",filetypes=[("ZIP","*.zip")])
        if dest:self.safely(lambda:(self.manager.backup(dest),self.info(self.l("Respaldo","Backup"),self.l("Copia guardada correctamente.","Backup saved."))))
    def open_path(self,path):
        if os.name=="nt":os.startfile(str(path))
        else:subprocess.Popen(["xdg-open",str(path)])
    def open_library(self):
        if self.group:self.safely(lambda:self.open_path(self.manager.group_path(self.group)))
    def open_game(self):
        if self.ensure_game():self.safely(lambda:self.open_path(self.manager.game))

if __name__=="__main__":
    App().mainloop()
