from pathlib import Path
import sys,json
from hwpx import HwpxDocument as D
def fill(src,data,out):
    keys=json.loads(Path(data).read_text(encoding='utf-8-sig'))
    if not keys or not all(k.strip() and isinstance(v,str) for k,v in keys.items()): raise ValueError('Invalid mapping')
    d=D.open(src)
    expected=[keys.get(p.text,p.text) for p in d.paragraphs]
    for k in keys:
        if sum(p.text==k for p in d.paragraphs)!=1: raise ValueError('Expected one standalone paragraph: '+k)
    for p,t in zip(d.paragraphs,expected):
        if p.text!=t: p.set_text_preserving_runs(t)
    d.save(out)
    check=D.open(out)
    if check.validate().issues or [p.text for p in check.paragraphs]!=expected: raise ValueError('Verify output')
def feedback(out,n):
    from openpyxl import Workbook, load_workbook
    from openpyxl.styles import Font,Alignment,PatternFill,Border,Side
    if not 1<=n<=100: raise ValueError('Check count')
    b=Workbook()
    s=b.active
    s.title='Revision Feedback'
    for col,width in zip('ABCD',[7,29,49,49]): s.column_dimensions[col].width=width
    def row(values,h,color,merge=False):
        s.append(values)
        i=s.max_row
        if merge:s.merge_cells(start_row=i,end_row=i,start_column=1,end_column=4)
        s.row_dimensions[i].height=h
        for c in s[i]:
            c.font=Font(name='Times New Roman',size=16 if i==1 else 12,bold=h!=60,color='173452')
            c.alignment=Alignment(horizontal='center' if merge or i==2 or c.column==1 else 'left',vertical='center',wrap_text=True)
            c.fill=PatternFill('solid',fgColor=color)
            edge=Side(style='thin',color='A3B6C7')
            c.border=Border(left=edge,right=edge,top=edge,bottom=edge)
    row(['Revision Feedback Table for Thesis Defense\n论文答辩修改意见反馈表'],55,'FFFFFF',True)
    row(['No.','Location in Thesis Dissertation',"Committee Member’s Comment","Author’s Response"],36,'EAF1F8')
    for j in range(n):
        row([f'Committee Member {j+1}   ____________________'],24,['B6CDE9','CBE2BA'][j%2],True)
        for i in range(1,4):row([i,None,None,None],60,'FFFFFF')
    s.freeze_panes='B3'
    s.print_title_rows='1:2'
    s.sheet_properties.pageSetUpPr.fitToPage=True
    s.page_setup.orientation='landscape'
    s.page_setup.fitToWidth=1
    s.page_setup.fitToHeight=0
    b.save(out)
    assert load_workbook(out).active.max_row==2+4*n
if __name__=='__main__':
    mode,*a=sys.argv[1:]
    out=a[-1] if mode=='fill' else a[0]
    if Path(out).exists(): raise FileExistsError(out)
    if mode=='fill': fill(*a)
    elif mode=='feedback': feedback(out,int(a[1]))
    else: raise ValueError(mode)
