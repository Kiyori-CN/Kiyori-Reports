import pathlib, sys
root=pathlib.Path('D:/10_Project/Kiyori')
for spec in sys.argv[1:]:
    path,sep,span=spec.partition('@')
    lines=(root/path).read_text(encoding='utf-8-sig').splitlines()
    start,end=map(int,span.split(':')) if sep else (1,len(lines))
    print('\nFILE',path,'TOTAL',len(lines))
    for i in range(start-1,min(end,len(lines))): print(f'{i+1}: {lines[i]}')
