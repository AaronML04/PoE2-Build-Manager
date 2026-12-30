"""PoE II Build Manager — desktop interface, v2.2."""
import os, subprocess, webbrowser, sys, shutil, threading, queue, tempfile, time
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog
from urllib.parse import urlsplit
from manager import (Manager, filter_files, search_key, safe_guide_url, check_update, THEMES, clean_generated_files)

BG="#100F0F"; PANEL="#1A1715"; SIDE="#171412"; TILE="#29231E"; GOLD="#DDB878"; TEXT="#F3E9D8"; MUTED="#B6A99A"; BORDER="#493C30"; GREEN="#94CF86"; DEEP="#12100F"
SURFACE="#211C18";SOFT="#392E24";DANGER="#F1A2A7"
NAV="#13110F"; HERO="#0B0B0B"
DISPLAY_FONT="Georgia"

# Dark palettes keep contrast readable; users choose a preferred accent.
PALETTES={
    "gold":("#DDB878","#3C2D20","#F3D499"),
    "emerald":("#8CDBBA","#233E35","#B1EDD3"),
    "violet":("#C6A7F2","#392B4B","#DDC5FC"),
    "crimson":("#F0A5A9","#472B31","#FFC5C8"),
}
SELECT="#3C2D20";ACCENT_LIGHT="#F3D499"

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
        self.title("PoE II · Build Manager 2.2")
        if os.name=="nt":
            try:
                import ctypes
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PoE2.BuildManager.Desktop")
            except (OSError,AttributeError):pass
        icon=Path(__file__).resolve().with_name("app.ico")
        if icon.exists():
            try:self.iconbitmap(default=str(icon))
            except tk.TclError:pass
        w=min(1080,self.winfo_screenwidth()-32);h=min(690,self.winfo_screenheight()-90)
        self.geometry(f"{w}x{h}");self.minsize(min(820,w),min(480,h))
        self.configure(bg=BG);self.option_add("*Font",("Segoe UI",10))
        self.manager=Manager()
        self.theme=self.manager.preference("theme","gold")
        if self.theme not in THEMES:self.theme="gold"
        apply_palette(self.theme)
        self.cleanup_results=queue.Queue();self.cleanup_running=False;self.last_cleanup=None
        self.install_dir=Path(sys.executable if getattr(sys,"frozen",False) else __file__).resolve().parent
        self.update_state="idle";self.update_revision="";self.update_manual=False
        self.update_results=queue.Queue()
        self.lang=self.manager.preference("language","es")
        if self.lang not in ("es","en"):self.lang="es"
        self.group=None;self.names=[];self.all_names=[]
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
        groups=self.manager.groups();active=self.manager.managed_groups();self.group=next((g for g in groups if g in active),groups[0] if groups else None)
        self.render()
        self.after_idle(lambda:self.dark_title(self))
        if os.name=="nt":
            self.after(1200,self.start_update_check)
            if getattr(sys,"frozen",False):self.after(1800,self.start_cleanup)


    def configure_styles(self):
        self.style.configure("Slim.Vertical.TScrollbar",background="#493C30",troughcolor=DEEP,bordercolor=DEEP,lightcolor="#493C30",darkcolor="#493C30",arrowcolor=MUTED,arrowsize=9,borderwidth=0)
        self.style.map("Slim.Vertical.TScrollbar",background=[("active","#525966"),("pressed","#626A77")])
        self.style.layout("Clean.Treeview",[("Treeview.treearea",{"sticky":"nswe"})])
        self.style.configure("Clean.Treeview",background=SIDE,fieldbackground=SIDE,foreground=TEXT,rowheight=48,borderwidth=0,font=("Segoe UI",10))
        self.style.map("Clean.Treeview",background=[("selected",SELECT)],foreground=[("selected",GOLD)])
        self.style.configure("Treeview",background=SIDE,fieldbackground=SIDE,foreground=TEXT,rowheight=48,borderwidth=0,font=("Segoe UI",10))
        self.style.map("Treeview",background=[("selected",SELECT)],foreground=[("selected",GOLD)])
        self.style.configure("TCombobox",fieldbackground=TILE,background=TILE,foreground=TEXT,arrowcolor=GOLD,bordercolor=BORDER,padding=7)
        self.style.map("TCombobox",fieldbackground=[("readonly",TILE)],foreground=[("readonly",TEXT)])
        self.style.configure("Variants.Treeview",background=DEEP,fieldbackground=DEEP,foreground=TEXT,rowheight=43,borderwidth=0,font=("Segoe UI",10))
        self.style.map("Variants.Treeview",background=[("selected",SELECT)],foreground=[("selected",GOLD)])
        self.style.configure("Variants.Treeview.Heading",background=TILE,foreground=TEXT,font=("Segoe UI",10,"bold"),padding=(8,8),relief="flat")
        self.style.map("Variants.Treeview.Heading",background=[("active",TILE)])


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
        tk.Label(copy,text=title,bg=PANEL,fg=TEXT,font=(DISPLAY_FONT,19,"bold"),wraplength=390,justify="left",anchor="w").pack(fill="x")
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
        header=tk.Frame(self,bg=NAV,padx=16,pady=11);header.pack(fill="x")
        brand=tk.Frame(header,bg=NAV);brand.pack(side="left")
        if "rune" in self.small_images:
            tk.Label(brand,image=self.small_images["rune"],bg=NAV).pack(side="left",padx=(0,9))
        self.text(brand,"PoE II Build Manager",18,TEXT,NAV,True).pack(side="left")
        self.text(brand,"2.2",9,MUTED,NAV).pack(side="left",padx=(9,0))
        self.button(header,self.l("Configuración","Settings"),self.settings).pack(side="right")
        self.update_button=self.button(header,self.l("Actualizaciones","Updates"),self.update_clicked)
        self.update_button.pack(side="right",padx=(0,6));self.paint_update_button()
        tk.Frame(self,bg=BORDER,height=1).pack(fill="x")

        footer=tk.Frame(self,bg=NAV,padx=15,pady=7);footer.pack(side="bottom",fill="x")
        self.status=self.text(footer,"",9,MUTED,NAV,anchor="w");self.status.pack(side="left",fill="x",expand=True)
        self.button(footer,self.l("↗ Abrir BuildPlanner","↗ Open BuildPlanner"),self.open_game).pack(side="right")
        self.button(footer,self.l("↻ Actualizar vista","↻ Refresh view"),lambda:self.safely(lambda:(self.refresh_groups(),self.refresh()))).pack(side="right",padx=6)
        body=tk.Frame(self,bg=BG,padx=14,pady=14);body.pack(fill="both",expand=True)
        self.sidebar=tk.Frame(body,bg=SIDE,width=238,padx=12,pady=12,highlightbackground=BORDER,highlightthickness=1)
        self.sidebar.pack(side="left",fill="y",padx=(0,12));self.sidebar.pack_propagate(False)
        side_header=tk.Frame(self.sidebar,bg=SIDE);side_header.pack(fill="x",pady=(0,12))
        self.text(side_header,self.l("Mis builds","My builds"),15,TEXT,SIDE,True).pack(side="left")
        self.group_count=self.text(side_header,"0",10,MUTED,SIDE);self.group_count.pack(side="right")
        self.button(self.sidebar,self.l("+ Nueva build","+ New build"),self.add_group,True).pack(fill="x",pady=(0,12))
        self.text(self.sidebar,self.l("Buscar builds","Search builds"),9,MUTED,SIDE,anchor="w").pack(fill="x",pady=(0,4))
        self.entry(self.sidebar,self.group_query).pack(fill="x",ipady=6,pady=(0,12))
        self.side_manage=tk.Frame(self.sidebar,bg=SIDE);self.side_manage.pack(side="bottom",fill="x",pady=(10,0))
        self.button(self.side_manage,self.l("Renombrar","Rename"),self.rename_group,group=True).pack(side="left",expand=True,fill="x",padx=(0,4))
        self.button(self.side_manage,self.l("Eliminar","Delete"),self.remove_group,group=True).pack(side="right",expand=True,fill="x")
        self.tree_frame=tk.Frame(self.sidebar,bg=SIDE);self.tree_frame.pack(fill="both",expand=True)
        scroll=ttk.Scrollbar(self.tree_frame,orient="vertical",style="Slim.Vertical.TScrollbar")
        self.tree=ttk.Treeview(self.tree_frame,show="tree",selectmode="browse",style="Clean.Treeview")
        self.tree.pack(side="left",fill="both",expand=True);self.tree.column("#0",width=190,minwidth=90,stretch=True)
        scroll.config(command=self.tree.yview);self.tree.config(yscrollcommand=lambda a,b:self.autoscroll(scroll,a,b,self.tree))
        self.tree.tag_configure("active",foreground=GREEN)
        self.tree.bind("<<TreeviewSelect>>",self.on_tree_select)
        self.tree_example=self.text(self.tree_frame,"",10,MUTED,SIDE,justify="left",anchor="w",wraplength=180)

        self.main=tk.Frame(body,bg=BG);self.main.pack(side="left",fill="both",expand=True)
        self.welcome=tk.Frame(self.main,bg=PANEL,highlightthickness=1,highlightbackground=BORDER)
        center=tk.Frame(self.welcome,bg=PANEL);center.place(relx=.5,rely=.48,anchor="center")
        if "rune" in self.images:tk.Label(center,image=self.images["rune"],bg=PANEL).pack(pady=(0,12))
        self.welcome_title=self.text(center,self.l("Tu biblioteca empieza aquí","Your library starts here"),23,TEXT,PANEL,True,justify="center");self.welcome_title.pack()
        self.welcome_copy=self.text(center,self.l("Crea una build e importa los archivos de tu guía. Podrás activarla sin mover archivos manualmente.","Create a build and import its guide files. You can activate it without moving files manually."),11,MUTED,PANEL,wraplength=360,justify="center");self.welcome_copy.pack(pady=(9,19))
        self.button(center,self.l("+ Crear build","+ Create build"),self.add_group,True).pack(ipadx=15,ipady=2)
        self.button(center,self.l("Importar archivos","Import files"),self.import_files).pack(pady=(8,0))

        self.work=tk.Frame(self.main,bg=BG)
        overview=tk.Frame(self.work,bg=PANEL,padx=16,pady=13,highlightbackground=BORDER,highlightthickness=1);overview.pack(fill="x",pady=(0,12))
        self.heading=self.text(overview,"",20,TEXT,PANEL,True,anchor="w",justify="left",wraplength=650);self.heading.pack(fill="x")
        overview.bind("<Configure>",lambda e:self.heading.config(wraplength=max(180,e.width-36)))
        self.hero_status=self.text(overview,"",10,MUTED,PANEL,anchor="w");self.hero_status.pack(fill="x",pady=(6,9))
        guide=tk.Frame(overview,bg=PANEL);guide.pack(fill="x")
        self.guide_label=self.text(guide,"",10,MUTED,PANEL,anchor="w",justify="left",wraplength=350)
        self.guide_label.pack(side="left",fill="x",expand=True)
        self.edit_guide_btn=self.button(guide,self.l("Añadir enlace","Add link"),self.edit_guide,group=True);self.edit_guide_btn.pack(side="right")
        self.open_guide_btn=self.button(guide,self.l("↗ Abrir guía","↗ Open guide"),self.open_current_guide,group=True);self.open_guide_btn.pack(side="right",padx=(0,5))

        toolbar=tk.Frame(self.work,bg=BG);toolbar.pack(fill="x",pady=(0,7))
        self.text(toolbar,self.l("Variantes","Variants"),15,TEXT,BG,True).pack(side="left")
        self.button(toolbar,self.l("＋ Importar archivos","＋ Import files"),self.import_files,True,group=True).pack(side="right")
        self.button(toolbar,self.l("Desde juego","From game"),self.import_existing,group=True).pack(side="right",padx=(0,6))
        search=tk.Frame(self.work,bg=BG);search.pack(fill="x",pady=(0,8))
        self.text(search,self.l("Buscar archivo","Find file"),9,MUTED,BG).pack(side="left",padx=(0,8))
        self.entry(search,self.file_query).pack(side="left",fill="x",expand=True,ipady=5)
        self.selection_status=self.text(search,"",9,MUTED,BG);self.selection_status.pack(side="right",padx=(7,0))
        actions=tk.Frame(self.work,bg=PANEL,padx=10,pady=9,highlightbackground=BORDER,highlightthickness=1);actions.pack(side="bottom",fill="x",pady=(9,0))
        self.activate_build_btn=self.button(actions,self.l("▶ Activar build","▶ Activate build"),lambda:self.activate(True),True,group=True);self.activate_build_btn.pack(side="left")
        self.activate_selection_btn=self.button(actions,self.l("Activar selección","Activate selection"),lambda:self.activate(False),group=True);self.activate_selection_btn.pack(side="left",padx=6)
        self.deactivate_btn=self.button(actions,self.l("Desactivar","Deactivate"),self.deactivate);self.deactivate_btn.pack(side="right")
        self.file_actions_btn=self.button(actions,"⋯",self.file_actions,group=True);self.file_actions_btn.pack(side="right",padx=6)
        self.drop_hint=self.text(self.work,self.l("Ctrl o Mayús para seleccionar varias variantes. Arrastra .build o ZIP aquí." if self.dnd else "Ctrl o Mayús para seleccionar varias variantes.","Ctrl or Shift to select multiple variants. Drop .build or ZIP here." if self.dnd else "Ctrl or Shift to select multiple variants."),9,MUTED,BG,anchor="w",wraplength=560,justify="left")
        self.drop_hint.pack(side="bottom",fill="x",pady=(6,0))
        self.host=tk.Frame(self.work,bg=DEEP,highlightbackground=BORDER,highlightthickness=1);self.host.pack(fill="both",expand=True)
        self.variant_tree=ttk.Treeview(self.host,columns=("state",),show="tree headings",selectmode="extended",style="Variants.Treeview")
        self.variant_tree.heading("#0",text=self.l("Archivo","File"),anchor="w")
        self.variant_tree.heading("state",text=self.l("Estado","Status"),anchor="w")
        self.variant_tree.column("#0",width=370,minwidth=110,stretch=True)
        self.variant_tree.column("state",width=130,minwidth=90,stretch=False)
        self.variant_tree.tag_configure("active",foreground=GREEN)
        self.variant_tree.tag_configure("external",foreground=GOLD)
        self.variant_tree.tag_configure("inactive",foreground=MUTED)
        self.variant_tree.pack(side="left",fill="both",expand=True)
        fscroll=ttk.Scrollbar(self.host,orient="vertical",style="Slim.Vertical.TScrollbar",command=self.variant_tree.yview)
        self.variant_tree.config(yscrollcommand=lambda a,b:self.autoscroll(fscroll,a,b,self.variant_tree))
        self.variant_tree.bind("<<TreeviewSelect>>",lambda e:self.update_selection())
        self.empty_hint=self.text(self.host,"",13,MUTED,DEEP,justify="center",wraplength=320)
        if self.dnd:
            for w in (self.host,self.variant_tree,self.empty_hint,self.drop_hint,self.tree,self.welcome):self.register_drop(w)
        self.group_query.trace_add("write",lambda *a:self.safely(self.apply_group_filter))
        self.file_query.trace_add("write",lambda *a:self.safely(self.refresh_files))
        self.refresh_groups();self.refresh()

    def visible_groups(self):
        groups=self.manager.groups()
        query=search_key(self.group_query.get().strip())
        # Include every older archived build. Archiving no longer hides user data.
        matched=[g for g in groups if not query or query in search_key(g)]
        visible=set(matched)
        for group in matched:
            parts=group.split("/")
            visible.update("/".join(parts[:i]) for i in range(1,len(parts)))
        return [g for g in groups if g in visible]

    def apply_group_filter(self):
        groups=self.visible_groups()
        if self.group not in groups:
            self.group=groups[0] if groups else None
            self.variant_tree.selection_remove(*self.variant_tree.selection())
            self.file_query.set("")
        self.refresh_groups();self.refresh()

    def refresh_groups(self):
        groups=self.visible_groups()
        active=self.manager.managed_groups()
        nodes=self.tree.get_children()
        if nodes:self.tree.delete(*nodes)
        for group in groups:
            parent,_,name=group.rpartition("/")
            params={"image":self.small_images[self.profile_icon(group)]} if self.profile_icon(group) in self.small_images else {}
            self.tree.insert(parent,"end",iid=group,text=("● " if group in active else "")+name,tags=("active",) if group in active else (),open=True,**params)
        if self.group and self.tree.exists(self.group):self.tree.selection_set(self.group);self.tree.see(self.group)
        self.group_count.config(text=str(len(self.manager.groups())))
        if groups:self.tree_example.place_forget()
        else:
            self.tree_example.config(text=self.l("Sin coincidencias","No matches") if self.manager.groups() else self.l("Todavía no tienes builds.","No builds yet."))
            self.tree_example.place(x=6,y=12)

    def on_tree_select(self,event=None):
        items=self.tree.selection()
        if items and items[0]!=self.group:
            self.group=items[0]
            self.variant_tree.selection_remove(*self.variant_tree.selection())
            self.file_query.set("");self.safely(self.refresh)

    def select_group(self,group):
        self.group=group
        if self.group_query.get():self.group_query.set("")
        self.variant_tree.selection_remove(*self.variant_tree.selection())
        self.file_query.set("")
        self.refresh_groups();self.refresh()

    def refresh(self):
        groups=self.manager.groups()
        if self.group is not None and self.group not in groups:self.group=None
        for button in self.group_controls:button.config(state="normal" if self.group else "disabled")
        if self.group:
            self.welcome.pack_forget()
            if not self.work.winfo_manager():self.work.pack(fill="both",expand=True)
            self.heading.config(text=self.group.replace("/","  /  "))
            self.refresh_guide()
        else:
            self.work.pack_forget()
            if not self.welcome.winfo_manager():self.welcome.pack(fill="both",expand=True)
            self.welcome_title.config(text=self.l("Sin coincidencias","No matches") if groups else self.l("Tu biblioteca empieza aquí","Your library starts here"))
            self.welcome_copy.config(text=self.l("Cambia la búsqueda o crea una build nueva.","Change the search or create a new build.") if groups else self.l("Crea una build e importa los archivos de tu guía. Podrás activarla sin mover archivos manualmente.","Create a build and import its guide files. You can activate it without moving files manually."))
        self.refresh_files()
        self.refresh_footer()

    def refresh_footer(self):
        active=self.manager.active_count();external=len(self.manager.existing_builds())
        self.status.config(text=self.l(f"{active} archivos gestionados activos  ·  {external} externos en el juego",f"{active} managed files active  ·  {external} external in game"))
        self.deactivate_btn.config(state="normal" if active else "disabled")

    def refresh_files(self,previous=None):
        previous=set(self.selected()) if previous is None else set(previous)
        self.all_names=[p.name for p in self.manager.sorted_builds(self.group)] if self.group else []
        self.statuses=self.manager.active_statuses(self.group) if self.group else {}
        self.names=filter_files(self.all_names,self.statuses,self.file_query.get(),"all")
        nodes=self.variant_tree.get_children()
        if nodes:self.variant_tree.delete(*nodes)
        for name in self.names:
            state=self.statuses.get(name,"")
            text=self.l("● Activa","● Active") if state=="activa" else self.l("Externa","External") if state=="externa" else self.l("Inactiva","Inactive")
            tag="active" if state=="activa" else "external" if state=="externa" else "inactive"
            self.variant_tree.insert("","end",iid=name,text=Path(name).stem,values=(text,),tags=(tag,))
        chosen=[name for name in self.names if name in previous]
        if chosen:self.variant_tree.selection_set(*chosen)
        active=sum(v=="activa" for v in self.statuses.values())
        external=sum(v=="externa" for v in self.statuses.values())
        self.hero_status.config(text=self.l(f"{len(self.all_names)} variantes · {active} activas"+(f" · {external} externas" if external else ""),f"{len(self.all_names)} variants · {active} active"+(f" · {external} external" if external else "")),fg=GREEN if active else MUTED)
        self.empty_hint.place_forget()
        if not self.names:
            self.empty_hint.config(text=self.l("Sin coincidencias","No matches") if self.all_names else self.l("Importa los archivos .build o ZIP de tu guía.","Import your guide's .build or ZIP files."))
            self.empty_hint.place(relx=.5,rely=.5,anchor="center")
        self.update_selection()

    def selected(self):
        return [n for n in self.variant_tree.selection() if n in self.names]

    def update_selection(self):
        n=len(self.selected())
        self.selection_status.config(text=self.l(f"{n} seleccionados",f"{n} selected") if n else "")
        self.activate_selection_btn.config(state="normal" if n else "disabled")
        self.file_actions_btn.config(state="normal" if n else "disabled")
        self.activate_build_btn.config(state="normal" if self.all_names else "disabled",bg=GOLD if self.all_names else TILE,fg=BG if self.all_names else MUTED)

    def refresh_guide(self):
        if not self.group:return
        url=safe_guide_url(self.manager.profile(self.group)["guide"])
        self.guide_label.config(text=self.l("Guía: ","Guide: ")+urlsplit(url).hostname if url else self.l("Sin enlace de guía","No guide link"))
        self.open_guide_btn.config(state="normal" if url else "disabled")
        self.edit_guide_btn.config(text=self.l("Editar enlace","Edit link") if url else self.l("Añadir enlace","Add link"))

    def open_current_guide(self):
        if self.group:self.open_guide(self.manager.profile(self.group)["guide"],self)

    def edit_guide(self):
        if not self.group:return
        group=self.group
        dlg=self.modal_window(self.l("Enlace de la guía","Guide link"),550)
        body=tk.Frame(dlg,bg=PANEL,padx=20,pady=18);body.pack(fill="both",expand=True)
        self.modal_heading(body,self.l("Enlace de la guía","Guide link"))
        self.text(body,self.l("Pega la URL de Mobalytics, Maxroll o cualquier guía web.","Paste the URL of Mobalytics, Maxroll or any web guide."),10,MUTED,PANEL,wraplength=475,justify="left",anchor="w").pack(fill="x",pady=(0,7))
        value=tk.StringVar(value=self.manager.profile(group)["guide"])
        entry=self.entry(body,value);entry.pack(fill="x",ipady=8);dlg._initial_focus=entry
        error=self.text(body,"",9,DANGER,PANEL,wraplength=470,justify="left");error.pack(anchor="w",pady=(5,0))
        def save(event=None):
            try:self.manager.set_guide(group,value.get())
            except (OSError,ValueError) as exc:error.config(text=str(exc));return
            dlg.destroy();self.refresh_guide()
        row=tk.Frame(body,bg=PANEL);row.pack(fill="x",pady=(12,0))
        self.button(row,self.l("Guardar","Save"),save,True).pack(side="right")
        self.button(row,self.l("Cancelar","Cancel"),dlg.destroy).pack(side="right",padx=6)
        self.button(row,self.l("Quitar enlace","Remove link"),lambda:(value.set(""),save())).pack(side="left")
        dlg.bind("<Return>",save);self.wait_modal(dlg,self)

    def file_actions(self):
        if not self.selected():return
        dlg=self.modal_window(self.l("Acciones de archivo","File actions"),360)
        pane=tk.Frame(dlg,bg=PANEL,padx=19,pady=17);pane.pack(fill="both",expand=True)
        self.modal_heading(pane,self.l("Acciones de archivo","File actions"))
        for label,action in [(self.l("Renombrar archivo","Rename file"),self.rename),(self.l("Mover a otra build","Move to another build"),self.move_selected),(self.l("Eliminar selección","Delete selection"),self.remove)]:
            self.button(pane,label,lambda a=action:(dlg.destroy(),a())).pack(fill="x",pady=3)
        self.button(pane,self.l("Cerrar","Close"),dlg.destroy).pack(anchor="e",pady=(12,0))
        self.wait_modal(dlg,self)

    def autoscroll(self,scroll,first,last,sibling):
        scroll.set(first,last)
        visible=float(first)>0.001 or float(last)<0.999
        if visible and not scroll.winfo_manager():scroll.pack(side="right",fill="y",before=sibling)
        elif not visible and scroll.winfo_manager():scroll.pack_forget()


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


    def profile_icon(self,group):
        chosen=self.manager.profile(group)["icon"] if group else "auto"
        return icon_key(group or "") if chosen=="auto" or chosen not in self.images else chosen


    def open_guide(self,url,parent):
        url=safe_guide_url(url)
        if not url:return
        try:
            if not webbrowser.open_new_tab(url):
                self.info(self.l("Enlace","Link"),url,parent)
        except Exception:
            self.info(self.l("Enlace","Link"),url,parent)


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
            groups=self.manager.groups();self.select_group(groups[0] if groups else None)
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


    def import_paths(self,files):
        if not self.group:return
        try:paths=self.manager.import_files(self.group,files)
        finally:self.refresh()
        self.info(self.l("Importación","Import"),self.l(f"{len(paths)} archivos importados.\n{len(self.manager.last_duplicates)} duplicados omitidos.",f"{len(paths)} files imported.\n{len(self.manager.last_duplicates)} duplicates skipped."))


    def import_files(self):
        if not self.group:
            self.add_group()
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
        def action():
            preserved=self.manager.activate(self.group,names);self.refresh_groups();self.refresh()
            if preserved:self.info(self.l("Archivos conservados","Files preserved"),self.l("Se han conservado archivos modificados en el juego: ","Modified game files were preserved: ")+", ".join(preserved))
        self.safely(action)


    def deactivate(self):
        def action():
            preserved=self.manager.deactivate();self.refresh_groups();self.refresh()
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
        self.text(content,self.l("Idioma","Language"),11,GOLD,PANEL,True).pack(anchor="w",pady=(16,5))
        language=tk.Frame(content,bg=PANEL);language.pack(fill="x")
        for i,label in enumerate(("Español","English")):
            self.button(language,("✓ " if self.lang==("es","en")[i] else "")+label,lambda j=i:(dlg.destroy(),self.change_language(j))).pack(side="left",padx=(0,6))
        self.button(content,self.l("Copia de seguridad","Full backup"),lambda:self.backup(dlg)).pack(anchor="w",pady=(12,0))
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


    def backup(self,parent=None):
        parent=parent or self
        from datetime import date
        dest=filedialog.asksaveasfilename(parent=parent,defaultextension=".zip",initialfile=f"PoE2-builds-{date.today()}.zip",filetypes=[("ZIP","*.zip")])
        if dest:self.safely(lambda:(self.manager.backup(dest),self.info(self.l("Respaldo","Backup"),self.l("Copia guardada correctamente.","Backup saved."),parent)))


    def open_path(self,path):
        if os.name=="nt":os.startfile(str(path))
        else:subprocess.Popen(["xdg-open",str(path)])


    def open_library(self):
        if self.group:self.safely(lambda:self.open_path(self.manager.group_path(self.group)))


    def open_game(self):
        if self.ensure_game():self.safely(lambda:self.open_path(self.manager.game))


if __name__=="__main__":
    App().mainloop()
