import subprocess,sys
ROOT="/Users/levi/Documents/医/共创/神农本草经"
F=f"{ROOT}/10_material/19_nas/01_经文辑佚/顾观光_神农本草经/顾观光_神农本草经_湖南科技2008合印滕弘会通.pdf"
OUT=f"{ROOT}/50_data/51_notes/滕弘会通/ocr_raw.txt"
tmp=f"{ROOT}/50_data/51_notes/滕弘会通/_p.png"
start,end=int(sys.argv[1]),int(sys.argv[2])
with open(OUT,'a',encoding='utf-8') as w:
    for p in range(start,end+1):
        subprocess.run(["gs","-q","-dNOPAUSE","-dBATCH","-sDEVICE=png16m","-r200",
                        f"-dFirstPage={p}",f"-dLastPage={p}",f"-sOutputFile={tmp}",F],
                       stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        r=subprocess.run(["tesseract",tmp,"stdout","-l","chi_sim"],capture_output=True)
        w.write(f"\n===== p{p} =====\n"+r.stdout.decode('utf-8','ignore'))
        w.flush()
print("done",start,end)
