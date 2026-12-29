"""PoE II Build Manager — desktop interface, v1.2."""
import os, subprocess
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
from manager import Manager, filter_files, search_key

BG="#101216"; PANEL="#191D24"; SIDE="#14171D"; TILE="#222831"; GOLD="#E5BE76"; TEXT="#F4F0E9"; MUTED="#A1A7B1"; BORDER="#303844"; GREEN="#80C59B"; DEEP="#111419"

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
        self.title("PoE II · Build Manager 1.2")
        if os.name=="nt":
            try:
                import ctypes
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PoE2.BuildManager.Desktop")
            except (OSError,AttributeError):pass
        icon=Path(__file__).resolve().with_name("app.ico")
        if icon.exists():
            try:self.iconbitmap(default=str(icon))
            except tk.TclError:pass
        self.geometry("1180x740");self.minsize(1000,620)
        self.configure(bg=BG);self.option_add("*Font",("Segoe UI",10))
        self.manager=Manager()
        self.lang=self.manager.preference("language","es")
        if self.lang not in ("es","en"):self.lang="es"
        self.view=self.manager.preference("view","cards")
        if self.view not in ("cards","list"):self.view="cards"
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
        self.style.configure("TScrollbar",background=TILE,troughcolor=DEEP,bordercolor=PANEL,arrowcolor=MUTED)
        self.style.configure("Treeview",background=SIDE,fieldbackground=SIDE,foreground=TEXT,rowheight=38,borderwidth=0,font=("Segoe UI",10))
        self.style.map("Treeview",background=[("selected","#3C3223")],foreground=[("selected",GOLD)])
        self.style.configure("TCombobox",fieldbackground=TILE,background=TILE,foreground=TEXT,arrowcolor=GOLD,bordercolor=BORDER,padding=6)
        self.style.map("TCombobox",fieldbackground=[("readonly",TILE)],foreground=[("readonly",TEXT)])
        groups=self.manager.groups();self.group=groups[0] if groups else None
        self.render()

    def l(self,es,en):
        return en if self.lang=="en" else es
    def text(self,parent,text,size=10,color=TEXT,bg=PANEL,bold=False,**kw):
        return tk.Label(parent,text=text,font=("Segoe UI",size,"bold" if bold else "normal"),fg=color,bg=bg,**kw)
    def button(self,parent,text,command,primary=False,group=False,**kw):
        b=tk.Button(parent,text=text,command=command,bg=GOLD if primary else TILE,fg=BG if primary else TEXT,
                    activebackground="#F2D292" if primary else BORDER,activeforeground=BG if primary else TEXT,
                    disabledforeground="#646B76",relief="flat",bd=0,padx=12,pady=8,cursor="hand2",font=("Segoe UI",10,"bold" if primary else "normal"),**kw)
        if group:self.group_controls.append(b)
        return b
    def entry(self,parent,var):
        return tk.Entry(parent,textvariable=var,bg=DEEP,fg=TEXT,insertbackground=TEXT,relief="flat",highlightthickness=1,
                        highlightbackground=BORDER,highlightcolor=GOLD,font=("Segoe UI",10))
    def combo(self,parent,values,current,callback):
        c=ttk.Combobox(parent,values=values,state="readonly",width=14)
        c.current(current);c.bind("<<ComboboxSelected>>",lambda e:callback(c.current()))
        return c
    def info(self,title,body,parent=None):
        messagebox.showinfo(title,body,parent=parent or self)
    def safely(self,fn):
        try:return fn()
        except Exception as exc:messagebox.showerror("Build Manager",str(exc),parent=self)

    def render(self):
        for widget in self.winfo_children():widget.destroy()
        self.group_controls=[]
        self.group_query=tk.StringVar();self.file_query=tk.StringVar()
        self.favorite_only=False;self.status_filter="all";self.card_selected=set();self.card_anchor=None
        header=tk.Frame(self,bg=BG,padx=22,pady=14);header.pack(fill="x")
        brand=tk.Frame(header,bg=BG);brand.pack(side="left")
        if "rune" in self.images:tk.Label(brand,image=self.images["rune"],bg=BG).pack(side="left",padx=(0,12))
        title=tk.Frame(brand,bg=BG);title.pack(side="left")
        self.text(title,"POE II  ·  V1.2",9,GOLD,BG,True).pack(anchor="w")
        self.text(title,"Build Manager",23,TEXT,BG,True).pack(anchor="w")
        self.button(header,self.l("Configuración","Settings"),self.settings).pack(side="right",padx=(7,0))
        self.button(header,self.l("Respaldo","Backup"),self.backup).pack(side="right",padx=(7,0))
        self.combo(header,("Español","English"),0 if self.lang=="es" else 1,self.change_language).pack(side="right",padx=(7,0))
        self.sidebar_toggle=self.button(header,self.l("Ocultar panel","Hide sidebar") if self.sidebar_visible else self.l("Mostrar panel","Show sidebar"),self.toggle_sidebar)
        self.sidebar_toggle.pack(side="right",padx=(7,0))

        body=tk.Frame(self,bg=BG,padx=22);body.pack(fill="both",expand=True)
        self.sidebar=tk.Frame(body,bg=SIDE,width=265,padx=14,pady=14);self.sidebar.pack_propagate(False)
        if self.sidebar_visible:self.sidebar.pack(side="left",fill="y",padx=(0,12))
        top=tk.Frame(self.sidebar,bg=SIDE);top.pack(fill="x")
        self.text(top,self.l("MIS BUILDS","MY BUILDS"),10,MUTED,SIDE,True).pack(side="left")
        self.group_count=self.text(top,"0",10,GOLD,SIDE);self.group_count.pack(side="right")
        self.text(self.sidebar,self.l("Buscar builds","Search builds"),9,MUTED,SIDE).pack(anchor="w",pady=(14,4))
        self.entry(self.sidebar,self.group_query).pack(fill="x",ipady=6)
        modes=tk.Frame(self.sidebar,bg=SIDE);modes.pack(fill="x",pady=8)
        self.build_filter=self.combo(modes,(self.l("Todas","All"),self.l("Favoritas ★","Favorites ★")),0,self.set_group_filter);self.build_filter.pack(fill="x")
        tree_frame=tk.Frame(self.sidebar,bg=SIDE);tree_frame.pack(fill="both",expand=True)
        scroll=ttk.Scrollbar(tree_frame,orient="vertical");scroll.pack(side="right",fill="y")
        self.tree=ttk.Treeview(tree_frame,show="tree",selectmode="browse",yscrollcommand=scroll.set);self.tree.pack(side="left",fill="both",expand=True);scroll.config(command=self.tree.yview)
        self.tree.column("#0",width=220,minwidth=100,stretch=True)
        self.tree.bind("<<TreeviewSelect>>",self.on_tree_select)
        self.tree_example=self.text(tree_frame,"",10,"#777D88",SIDE,justify="left",anchor="w")
        self.button(self.sidebar,self.l("+ Crear build","+ Create build"),self.add_group,True).pack(fill="x",pady=(12,5))
        controls=tk.Frame(self.sidebar,bg=SIDE);controls.pack(fill="x")
        self.button(controls,self.l("Renombrar","Rename"),self.rename_group,group=True).pack(side="left",fill="x",expand=True,padx=(0,4))
        self.button(controls,self.l("Eliminar","Delete"),self.remove_group,group=True).pack(side="left",fill="x",expand=True)

        self.main=tk.Frame(body,bg=PANEL,padx=20,pady=16);self.main.pack(side="left",fill="both",expand=True)
        hero=tk.Frame(self.main,bg=PANEL);hero.pack(fill="x",pady=(0,14))
        self.hero_icon=tk.Label(hero,bg=PANEL);self.hero_icon.pack(side="left",padx=(0,12))
        details=tk.Frame(hero,bg=PANEL);details.pack(side="left",fill="x",expand=True)
        self.heading=self.text(details,"",20,TEXT,PANEL,True,anchor="w",wraplength=365,justify="left");self.heading.pack(fill="x")
        self.count=self.text(details,"",10,MUTED,PANEL,anchor="w");self.count.pack(fill="x",pady=(4,0))
        self.favorite_button=self.button(hero,"☆",self.toggle_favorite,group=True);self.favorite_button.pack(side="right")
        tools_top=tk.Frame(self.main,bg=PANEL);tools_top.pack(fill="x",pady=(0,10))
        self.button(tools_top,self.l("Importar archivos","Import files"),self.import_files,True,group=True).pack(side="left")
        self.button(tools_top,self.l("Importar existentes","Import existing"),self.import_existing,group=True).pack(side="left",padx=7)
        self.status_combo=self.combo(tools_top,(self.l("Todos","All files"),self.l("Activos","Active"),self.l("Externos","External"),self.l("Inactivos","Inactive")),0,self.set_status_filter)
        self.status_combo.pack(side="right")
        toolbar=tk.Frame(self.main,bg=PANEL);toolbar.pack(fill="x",pady=(0,12))
        self.text(toolbar,self.l("Buscar archivos","Search files"),9,MUTED,PANEL).pack(side="left",padx=(0,7))
        self.entry(toolbar,self.file_query).pack(side="left",fill="x",expand=True,ipady=6,padx=(0,8))
        self.list_btn=self.button(toolbar,self.l("Lista","List"),lambda:self.set_view("list"));self.list_btn.pack(side="right",padx=(4,0))
        self.cards_btn=self.button(toolbar,self.l("Tarjetas","Cards"),lambda:self.set_view("cards"));self.cards_btn.pack(side="right")

        self.host=tk.Frame(self.main,bg=DEEP,highlightbackground=BORDER,highlightthickness=1);self.host.pack(fill="both",expand=True)
        self.list_frame=tk.Frame(self.host,bg=DEEP)
        scrollbar=ttk.Scrollbar(self.list_frame,orient="vertical");scrollbar.pack(side="right",fill="y")
        self.listbox=tk.Listbox(self.list_frame,yscrollcommand=scrollbar.set,selectmode="extended",bg=DEEP,fg=TEXT,
            selectbackground="#58482D",selectforeground="#FFE0A0",highlightthickness=0,relief="flat",font=("Segoe UI",11),exportselection=False,activestyle="none")
        self.listbox.pack(fill="both",expand=True);scrollbar.config(command=self.listbox.yview)
        self.listbox.bind("<Double-Button-1>",lambda e:self.activate(False))
        self.card_frame=tk.Frame(self.host,bg=DEEP)
        self.canvas=tk.Canvas(self.card_frame,bg=DEEP,highlightthickness=0)
        card_scroll=ttk.Scrollbar(self.card_frame,orient="vertical",command=self.canvas.yview);card_scroll.pack(side="right",fill="y")
        self.canvas.config(yscrollcommand=card_scroll.set);self.canvas.pack(side="left",fill="both",expand=True)
        self.card_inner=tk.Frame(self.canvas,bg=DEEP,padx=8,pady=8)
        self.card_window=self.canvas.create_window((0,0),window=self.card_inner,anchor="nw")
        self.card_inner.bind("<Configure>",lambda e:self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>",self.resize_cards)
        self.canvas.bind("<MouseWheel>",self.scroll_cards)
        self.empty_hint=self.text(self.host,"",13,"#858B95",DEEP,justify="center",wraplength=400)
        self.drop_hint=self.text(self.main,self.l("Arrastra archivos .build o ZIP aquí" if self.dnd else "Importa archivos .build o ZIP desde el botón","Drop .build or ZIP files here" if self.dnd else "Import .build or ZIP files using the button"),9,MUTED,PANEL)
        self.drop_hint.pack(anchor="w",pady=(6,0))
        actions=tk.Frame(self.main,bg=PANEL);actions.pack(fill="x",pady=(10,8))
        self.button(actions,self.l("Renombrar","Rename"),self.rename,group=True).pack(side="left")
        self.button(actions,self.l("Eliminar","Delete"),self.remove,group=True).pack(side="left",padx=5)
        self.button(actions,self.l("Mover a…","Move to…"),self.move_selected,group=True).pack(side="left")
        self.button(actions,self.l("Duplicados","Duplicates"),self.show_duplicates,group=True).pack(side="left",padx=5)
        self.button(actions,self.l("Abrir carpeta","Open folder"),self.open_library,group=True).pack(side="right")
        bottom=tk.Frame(self.main,bg=PANEL);bottom.pack(fill="x")
        self.button(bottom,self.l("Activar selección","Activate selection"),lambda:self.activate(False),True,group=True).pack(side="left")
        self.button(bottom,self.l("Activar build","Activate build"),lambda:self.activate(True),group=True).pack(side="left",padx=7)
        self.button(bottom,self.l("Desactivar","Deactivate"),self.deactivate).pack(side="right")
        foot=tk.Frame(self,bg=BG,padx=22,pady=12);foot.pack(fill="x")
        self.status=self.text(foot,"",10,GREEN,BG);self.status.pack(side="left")
        self.button(foot,self.l("Actualizar vista","Refresh view"),lambda:self.safely(self.refresh)).pack(side="left",padx=10)
        self.button(foot,self.l("Abrir BuildPlanner","Open BuildPlanner"),self.open_game).pack(side="right")
        if self.dnd:
            for widget in (self.host,self.listbox,self.canvas,self.card_inner,self.empty_hint,self.drop_hint,self.tree):
                self.register_drop(widget)
        self.group_query.trace_add("write",lambda *a:self.safely(self.apply_group_filter))
        self.file_query.trace_add("write",lambda *a:self.safely(self.refresh_files))
        self.refresh_groups();self.refresh()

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
        self.sidebar_toggle.config(text=self.l("Ocultar panel","Hide sidebar") if self.sidebar_visible else self.l("Mostrar panel","Show sidebar"))
    def set_group_filter(self,index):
        self.favorite_only=bool(index);self.apply_group_filter()
    def set_status_filter(self,index):
        self.status_filter=("all","activa","externa","inactive")[index];self.refresh_files()
    def apply_group_filter(self):
        groups=self.manager.filtered_groups(self.group_query.get(),self.favorite_only)
        if self.group not in groups:
            self.group=groups[0] if groups else None
            self.card_selected.clear();self.listbox.selection_clear(0,"end")
        self.refresh_groups();self.refresh()
    def refresh_groups(self):
        groups=self.manager.filtered_groups(self.group_query.get(),self.favorite_only);favorites=self.manager.favorites()
        opened={g for g in groups if self.tree.exists(g) and self.tree.item(g,"open")}
        nodes=self.tree.get_children()
        if nodes:self.tree.delete(*nodes)
        for group in groups:
            parent,_,name=group.rpartition("/")
            params={"image":self.small_images[icon_key(group)]} if icon_key(group) in self.small_images else {}
            self.tree.insert(parent,"end",iid=group,text=("★ " if group in favorites else "")+name,open=group in opened or not parent,**params)
        if self.group and self.tree.exists(self.group):self.tree.selection_set(self.group);self.tree.see(self.group)
        self.group_count.config(text=str(len(self.manager.groups())))
        if groups:self.tree_example.place_forget()
        else:
            self.tree_example.config(text=self.l("Sin coincidencias","No matches") if self.manager.groups() else self.l("Ej.: Mercenario de granadas","e.g. Grenade Mercenary"))
            self.tree_example.place(x=8,y=14)
    def on_tree_select(self,event=None):
        items=self.tree.selection()
        if items and items[0]!=self.group:
            self.group=items[0];self.card_selected.clear();self.listbox.selection_clear(0,"end");self.file_query.set("");self.safely(self.refresh)
    def select_group(self,group):
        self.group=group
        self.favorite_only=False;self.build_filter.current(0)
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
        key=icon_key(self.group or "")
        self.hero_icon.config(image=self.images.get(key,""))
        self.heading.config(text=self.group.replace("/","  /  ") if self.group else self.l("Tu biblioteca","Your library"))
        self.favorite_button.config(text=self.l("★ Favorita","★ Favorite") if self.group in self.manager.favorites() else self.l("☆ Favorita","☆ Favorite"))
        self.refresh_files()
        self.status.config(text=self.l(f"● {self.manager.active_count()} activas  ·  {len(self.manager.existing_builds())} externas",f"● {self.manager.active_count()} active  ·  {len(self.manager.existing_builds())} external"))
    def status_text(self,status):
        return self.l("Activa","Active") if status=="activa" else self.l("Externa","External") if status=="externa" else self.l("Inactiva","Inactive")
    def refresh_files(self,previous=None):
        if not hasattr(self,"host"):return
        previous=set(self.selected()) if previous is None else set(previous)
        self.all_names=[p.name for p in self.manager.builds(self.group)] if self.group else []
        self.statuses=self.manager.active_statuses(self.group) if self.group else {}
        self.names=filter_files(self.all_names,self.statuses,self.file_query.get(),self.status_filter)
        self.card_selected=previous & set(self.names)
        self.count.config(text=self.l(f"{len(self.names)} de {len(self.all_names)} archivos",f"{len(self.names)} of {len(self.all_names)} files") if self.group else self.l("Crea una build para importar archivos.","Create a build to import files."))
        self.listbox.delete(0,"end")
        for idx,name in enumerate(self.names):
            status=self.statuses.get(name,"")
            self.listbox.insert("end",f"  {self.status_text(status):<10}  {name}")
            if status:self.listbox.itemconfig(idx,foreground=GREEN if status=="activa" else GOLD)
            if name in self.card_selected:self.listbox.selection_set(idx)
        self.empty_hint.place_forget()
        self.list_frame.pack_forget();self.card_frame.pack_forget()
        self.list_btn.config(bg=GOLD if self.view=="list" else TILE,fg=BG if self.view=="list" else TEXT)
        self.cards_btn.config(bg=GOLD if self.view=="cards" else TILE,fg=BG if self.view=="cards" else TEXT)
        if self.view=="cards":self.card_frame.pack(fill="both",expand=True);self.render_cards()
        else:self.list_frame.pack(fill="both",expand=True)
        if not self.names:
            text=self.l("Sin coincidencias","No matches") if self.all_names else self.l("Importa los archivos .build o ZIP de tu guía","Import your guide's .build or ZIP files") if self.group else self.l("Crea tu primera build\nEj.: Mercenario de granadas","Create your first build\ne.g. Grenade Mercenary")
            self.empty_hint.config(text=text);self.empty_hint.place(relx=.5,rely=.5,anchor="center")
    def set_view(self,view):
        previous=set(self.selected())
        self.view=view;self.manager.set_preference("view",view);self.refresh_files(previous)
    def resize_cards(self,event):
        self.canvas.itemconfigure(self.card_window,width=event.width)
        if self.view=="cards":self.render_cards()
    def scroll_cards(self,event):
        self.canvas.yview_scroll(-int(event.delta/120) if event.delta else 0,"units")
    def render_cards(self):
        for widget in self.card_inner.winfo_children():widget.destroy()
        columns=2 if self.canvas.winfo_width()>590 else 1
        wrap=max(110,min(310,(self.canvas.winfo_width()-36)//columns-100))
        for col in range(2):self.card_inner.grid_columnconfigure(col,weight=1 if col<columns else 0,uniform="cards" if col<columns else "")
        self.card_buttons={}
        for i,name in enumerate(self.names):
            status=self.statuses.get(name,"")
            selected=name in self.card_selected
            key=icon_key(self.group or "")
            attrs={"image":self.images[key],"compound":"left"} if key in self.images else {}
            b=tk.Button(self.card_inner,text=("✓ " if selected else "  ")+Path(name).stem+"\n"+self.status_text(status),
                       command=lambda n=name:self.toggle_card(n),bg="#3B3022" if selected else TILE,fg=GOLD if selected else GREEN if status=="activa" else GOLD if status=="externa" else TEXT,
                       activebackground="#3B3022",activeforeground=GOLD,anchor="w",justify="left",relief="flat",bd=0,padx=12,pady=12,wraplength=wrap,cursor="hand2",
                       font=("Segoe UI",10),**attrs)
            b.grid(row=i//columns,column=i%columns,padx=5,pady=5,sticky="nsew",ipady=2);self.card_buttons[name]=b
            b.bind("<MouseWheel>",self.scroll_cards)
            if self.dnd:self.register_drop(b)
    def toggle_card(self,name):
        if name in self.card_selected:self.card_selected.remove(name)
        else:self.card_selected.add(name)
        b=self.card_buttons.get(name)
        if b:
            selected=name in self.card_selected
            b.config(text=("✓ " if selected else "  ")+Path(name).stem+"\n"+self.status_text(self.statuses.get(name,"")),bg="#3B3022" if selected else TILE,fg=GOLD if selected else GREEN if self.statuses.get(name)=="activa" else GOLD if self.statuses.get(name)=="externa" else TEXT)
    def selected(self):
        if self.view=="cards":return [n for n in self.names if n in self.card_selected]
        return [self.names[i] for i in self.listbox.curselection() if i<len(self.names)] if hasattr(self,"listbox") else []
    def add_group(self):
        name=simpledialog.askstring(self.l("Crear build","Create build"),self.l("Nombre de la build:\nEj.: Mercenario de granadas","Build name:\ne.g. Grenade Mercenary"),parent=self)
        if name:self.safely(lambda:self.select_group(self.manager.add_group(name.strip())))
    def rename_group(self):
        if not self.group:return
        name=simpledialog.askstring(self.l("Renombrar build","Rename build"),self.l("Nuevo nombre:","New name:"),initialvalue=self.group.rsplit("/",1)[-1],parent=self)
        if name:self.safely(lambda:self.select_group(self.manager.rename_group(self.group,name)))
    def remove_group(self):
        if not self.group:return
        if not messagebox.askyesno(self.l("Eliminar build","Delete build"),self.l(f"¿Mover '{self.group}' y todos sus archivos y subcarpetas a la papelera? Las copias activas se conservan hasta desactivar.",f"Move '{self.group}' and all its files and subfolders to the app trash? Active copies remain until deactivated."),parent=self):return
        def action():
            self.manager.remove_group(self.group)
            groups=self.manager.groups();self.select_group(groups[0] if groups else None)
        self.safely(action)
    def move_selected(self):
        names=self.selected()
        if not names:return self.info(self.l("Mover","Move"),self.l("Selecciona al menos un archivo.","Select at least one file."))
        targets=[g for g in self.manager.groups() if g!=self.group]
        if not targets:return self.info(self.l("Mover","Move"),self.l("Crea otra build primero.","Create another build first."))
        dialog=tk.Toplevel(self);dialog.title(self.l("Mover archivos","Move files"));dialog.configure(bg=PANEL);dialog.geometry("420x390");dialog.transient(self);dialog.grab_set()
        self.text(dialog,self.l("Selecciona el destino","Select destination"),12,TEXT,PANEL,True).pack(anchor="w",padx=15,pady=12)
        items=tk.Listbox(dialog,bg=DEEP,fg=TEXT,selectbackground="#58482D",exportselection=False);items.pack(fill="both",expand=True,padx=15)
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
        self.button(dialog,self.l("Mover","Move"),lambda:self.safely(move),True).pack(pady=12)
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
            dialog=tk.Toplevel(self);dialog.title(self.l("Importar existentes","Import existing"));dialog.configure(bg=PANEL);dialog.geometry("650x470");dialog.transient(self);dialog.grab_set()
            self.text(dialog,self.l("Archivos externos detectados","External files detected"),17,GOLD,PANEL,True).pack(anchor="w",padx=18,pady=(15,5))
            self.text(dialog,self.l("Destino: ","Destination: ")+self.group,10,MUTED,PANEL).pack(anchor="w",padx=18,pady=(0,10))
            frame=tk.Frame(dialog,bg=PANEL);frame.pack(fill="both",expand=True,padx=18)
            scroll=ttk.Scrollbar(frame,orient="vertical");scroll.pack(side="right",fill="y")
            items=tk.Listbox(frame,bg=DEEP,fg=TEXT,selectmode="extended",selectbackground="#58482D",exportselection=False,yscrollcommand=scroll.set);items.pack(fill="both",expand=True);scroll.config(command=items.yview)
            for path in paths:items.insert("end",path.name)
            items.selection_set(0,"end");archive=tk.BooleanVar(value=False)
            tk.Checkbutton(dialog,text=self.l("Retirar originales del juego después de guardar un respaldo","Remove originals from game after making a backup"),variable=archive,bg=PANEL,fg=TEXT,selectcolor=SIDE,activebackground=PANEL,activeforeground=TEXT,anchor="w").pack(fill="x",padx=18,pady=(10,2))
            self.text(dialog,self.l("Si no marcas esta opción, se conservan los originales.","If unchecked, originals stay in BuildPlanner."),10,MUTED,PANEL).pack(anchor="w",padx=18)
            def do_import():
                names=[paths[i].name for i in items.curselection()]
                if not names:return
                if archive.get() and not messagebox.askyesno(self.l("Confirmar respaldo","Confirm backup"),self.l(f"¿Respaldar y retirar {len(names)} archivos del juego? Solo se retirarán tras verificar el contenido.",f"Back up and remove {len(names)} game files? Only verified copies will be removed."),parent=dialog):return
                def run():
                    try: imported,archived,folder=self.manager.import_existing(self.group,names,archive.get())
                    finally:self.refresh()
                    dialog.destroy()
                    self.info(self.l("Importación","Import"),self.l(f"{len(imported)} nuevos, {len(self.manager.last_duplicates)} duplicados omitidos, {len(archived)} respaldados.",f"{len(imported)} new, {len(self.manager.last_duplicates)} duplicates skipped, {len(archived)} backed up.")+(f"\n{folder}" if folder else ""))
                self.safely(run)
            self.button(dialog,self.l("Importar selección","Import selection"),do_import,True).pack(pady=14)
        self.safely(action)
    def ensure_game(self):
        if not self.manager.game.is_dir():
            messagebox.showwarning(self.l("Carpeta no encontrada","Folder not found"),self.l("Selecciona BuildPlanner en Configuración.","Select BuildPlanner in Settings."),parent=self);self.settings()
        return self.manager.game.is_dir()
    def activate(self,all_group):
        names=self.all_names if all_group else self.selected()
        if not names:return self.info(self.l("Activar","Activate"),self.l("Selecciona al menos un archivo.","Select at least one file."))
        if not self.ensure_game():return
        def action():
            preserved=self.manager.activate(self.group,names);self.refresh()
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
        new=simpledialog.askstring(self.l("Renombrar","Rename"),self.l("Nuevo nombre:","New name:"),initialvalue=Path(names[0]).stem,parent=self)
        if new:self.safely(lambda:(self.manager.rename(self.group,names[0],new),self.refresh()))
    def remove(self):
        names=self.selected()
        if not names:return
        if messagebox.askyesno(self.l("Eliminar","Delete"),self.l(f"¿Mover {len(names)} archivos a la papelera? Las copias activas no se modifican hasta desactivar.",f"Move {len(names)} files to the app trash? Active copies remain until deactivated."),parent=self):
            self.safely(lambda:([self.manager.remove(self.group,n) for n in names],self.refresh()))
    def settings(self):
        path=filedialog.askdirectory(parent=self,title=self.l("Selecciona BuildPlanner","Select BuildPlanner"),initialdir=str(self.manager.game if self.manager.game.exists() else Path.home()))
        if path:self.safely(lambda:(self.manager.set_game(path),self.refresh()))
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
