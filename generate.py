import json,zipfile,contextlib,io,sys
from pathlib import Path
if len(sys.argv)!=2: raise SystemExit('Usage: python generate.py path/to/academy-source.zip')
z=zipfile.ZipFile(sys.argv[1])
lessons=json.loads(z.read('academy/src/data/course.json'))['sections'][0]['topics']
qs=[]; ps=[]
def add(t,kind,prompt,code,options,answer,why):
 qs.append(dict(id=f'Q{len(qs)+1:02}',topic=t,kind=kind,prompt=prompt,code=code,options=options,answer=answer,why=why,seconds=35 if kind in ('output','missing','multi') else 25))
def out(t,code):
 f=io.StringIO()
 with contextlib.redirect_stdout(f): exec(code,{})
 add(t,'output','Konsol natijasini aynan yozing.',code,[],f.getvalue().removesuffix('\n'),'Kod qatorlari ketma-ket bajariladi; natijani Python bilan tekshiring.')
def tf(t,p,a,w):add(t,'tf',p,'',['Rost','Yolg‘on'],'Rost' if a else 'Yolg‘on',w)
def multi(t,p,opts,a,w,code=''):add(t,'multi',p,code,opts,a,w)
def miss(t,p,c,a,w):add(t,'missing',p,c,[],a,w)
# Four questions per lesson; two selected per lesson (one from each pair).
out(1,'print(2 + 3)\nprint("Python")');tf(1,'Python katta va kichik harflarni farqlaydi.',True,'print va Print turli nomlar.');multi(1,'To‘g‘ri fikrlarni belgilang.',['Blok chekinish bilan ajratiladi','Odatda 4 bo‘sh joy ishlatiladi','Har qator oxirida ; majburiy','Python katta-kichik harfni farqlamaydi'],['Blok chekinish bilan ajratiladi','Odatda 4 bo‘sh joy ishlatiladi'],'Chekinish blokni belgilaydi.');miss(1,'Ekranga 7 chiqishi uchun nomni yozing.','___(3 + 4)','print','print natijani chiqaradi.')
out(2,'print(1, 2, 3, sep="-")\nprint("A", end="!")\nprint("B")');tf(2,'sep argumenti qiymatlar orasidagi ajratgichni belgilaydi.',True,'end esa qator oxirini belgilaydi.');multi(2,'Qaysi buyruqlar A-B chiqaradi?',['print("A", "B", sep="-")','print("A-B")','print("A", "B")','print("A", "B", sep="")'],['print("A", "B", sep="-")','print("A-B")'],'Ajratgich yoki tayyor satr.');miss(2,'AB bir qatorda chiqsin.','print("A", ___="")\nprint("B")','end','end yangi qatorni almashtiradi.')
out(3,'print("A")\n# print("B")\nprint("C")');tf(3,'# bilan boshlangan izoh bajarilmaydi.',True,'Izoh interpretator tomonidan bajarilmaydi.');multi(3,'Izoh haqida to‘g‘ri fikrlar.',['Kod maqsadini tushuntiradi','# bir qatorli izoh','Har izoh ekranga chiqadi','Izoh o‘zgaruvchi yaratadi'],['Kod maqsadini tushuntiradi','# bir qatorli izoh'],'Izoh kodni tushuntiradi.');miss(3,'Ikkinchi qatorni izohga aylantiring (belgini yozing).','print("A")\n___ print("B")','#','# izohni boshlaydi.')
out(4,'ball = 20\nball = ball + 5\nprint(ball)');tf(4,'O‘zgaruvchi nomi raqam bilan boshlanishi mumkin.',False,'Nom raqam bilan boshlanmaydi.');multi(4,'Yaroqli o‘zgaruvchi nomlarini belgilang.',['talaba_ismi','ball2','2ball','talaba ismi'],['talaba_ismi','ball2'],'Nomda bo‘sh joy bo‘lmaydi.');miss(4,'Klaviaturadan satr olish funksiyasi.','ism = ___()','input','input satr qaytaradi.')
out(5,'a, b = 4, 9\na, b = b, a\nprint(a, b)');tf(5,'a = b = c = 0 uchala nomga 0 qiymatini beradi.',True,'Zanjirli qiymat berish.');multi(5,'a va b ga 3 va 5 beruvchi yozuvlar.',['a, b = 3, 5','a = 3; b = 5','a = b = 3','a, b = 5, 3'],['a, b = 3, 5','a = 3; b = 5'],'Qiymatlar tartibi muhim.');miss(5,'Qiymatlarni almashtiring.','a, b = 3, 7\na, b = ___\nprint(a, b)','b, a','Bir vaqtda almashtirish.')
out(6,'x = 5\ndef f():\n    x = 8\n    print(x)\nf()\nprint(x)');tf(6,'Funksiya ichidagi lokal nom tashqaridagi bir xil nomni avtomatik o‘zgartiradi.',False,'Lokal va global nomlar farqlanadi.');multi(6,'Global o‘zgaruvchi haqida to‘g‘ri fikrlar.',['Funksiya tashqarisida yaratilishi mumkin','global orqali funksiya ichida qayta qiymat beriladi','Har lokal nom global bo‘ladi','global satr metodi'],['Funksiya tashqarisida yaratilishi mumkin','global orqali funksiya ichida qayta qiymat beriladi'],'global tashqi nomga murojaat qiladi.');miss(6,'Tashqi x ni o‘zgartirish kalit so‘zi.','x = 0\ndef f():\n    ___ x\n    x = 1','global','global deklaratsiyasi.')
out(7,'print(5 + 5)\nprint("5" + "5")');tf(7,'"42" qiymatining turi int.',False,'Qo‘shtirnoq ichidagi qiymat str.');multi(7,'int turidagi qiymatlar.',['42','-7','3.5','"42"'],['42','-7'],'Butun qiymatlar int.');miss(7,'Qiymat turini aniqlovchi funksiya.','print(___(42))','type','type qiymat turini beradi.')
out(8,'print(int(-3.8))\nprint(float(7))');tf(8,'int("3.5") xatosiz 3 qaytaradi.',False,'Kasr ko‘rinishidagi satr bevosita int ga aylanmaydi.');multi(8,'Natijasi 5 bo‘lgan ifodalar.',['int("5")','int(5.9)','float("5.5")','int(4.9)'],['int("5")','int(5.9)'],'int kasr qismini tashlaydi.');miss(8,'Sonni satrga aylantiring.','print("Yosh: " + ___(17))','str','str satr hosil qiladi.')
out(9,'print(17 // 5, 17 % 5)\nprint(abs(-7))');tf(9,'7 / 2 natijasi 3.5.',True,'/ oddiy bo‘lish.');multi(9,'Natijasi 9 bo‘lgan ifodalar.',['3 ** 2','abs(-9)','10 // 2','10 % 3'],['3 ** 2','abs(-9)'],'Daraja va modul.');miss(9,'Ildizni hisoblash metodini yozing.','import math\nprint(math.___(81))','sqrt','sqrt kvadrat ildiz.')
out(10,'print(bool(0), bool("0"))\nprint(None is None)');tf(10,'Bo‘sh satr bool orqali False bo‘ladi.',True,'Bo‘sh satr falsy qiymat.');multi(10,'False qaytaruvchi ifodalar.',['bool(0)','bool("")','bool("False")','bool(1)'],['bool(0)','bool("")'],'Bo‘sh va nol qiymatlar False.');miss(10,'Hech qanday qiymatni ifodalovchi maxsus qiymat.','natija = ___','None','None qiymat yo‘qligini bildiradi.')
out(11,'p = "Python"\nprint(p[1], p[-1])');tf(11,'Satrning birinchi belgisi 1-indeksda.',False,'Indeks 0 dan boshlanadi.');multi(11,'p = "MIRAE" bo‘lsa A ni beradigan ifodalar.',['p[3]','p[-2]','p[2]','p[-1]'],['p[3]','p[-2]'],'A indekslari 3 va -2.');miss(11,'Satr uzunligini toping.','print( ___("MIRAE"))','len','len belgilar soni.')
out(12,'s = "0123456789"\nprint(s[3:8])\nprint(s[::2])');tf(12,'s[1:4] kesimiga 4-indeks kirmaydi.',True,'Stop chegarasi kirmaydi.');multi(12,'s = "PYTHON" bo‘lsa PY natijasini beradigan kesimlar.',['s[:2]','s[0:2]','s[1:3]','s[-2:]'],['s[:2]','s[0:2]'],'0 va 1 indekslar.');miss(12,'Satrni teskari aylantirish uchun qadam.','print("salom"[::___])','-1','Manfiy qadam teskari yuradi.')
out(13,'s = "  mirae academy  "\nprint(s.strip().title())');tf(13,'find topilmagan qism uchun -1 qaytaradi.',True,'-1 topilmaganini bildiradi.');multi(13,'"SALOM" natijasini beruvchi ifodalar.',['"salom".upper()','"SALOM".strip()','"salom".title()','"SALOM".lower()'],['"salom".upper()','"SALOM".strip()'],'upper katta harfga o‘tkazadi.');miss(13,'Barcha harflarni kichraytiring.','print("PYTHON".___())','lower','lower kichik harflar.')
out(14,'s = "Py"\ns += "thon"\nprint(s)\nprint("*" * 4)');tf(14,'"5" + "3" natijasi 8.',False,'Satrlar birlashib 53 bo‘ladi.');multi(14,'"abab" hosil qiladigan ifodalar.',['"ab" * 2','"ab" + "ab"','"a" * 4','"ab" + "ba"'],['"ab" * 2','"ab" + "ab"'],'Ulash va takrorlash.');miss(14,'5 ta yulduz hosil qiluvchi operator.','print("*" ___ 5)','*','* satrni takrorlaydi.')
out(15,'x = 3.14159\nprint(f"{x:.2f}")\nprint(f"{7:03d}")');tf(15,'f-satr ichidagi jingalak qavsda ifoda yozish mumkin.',True,'Ifoda hisoblanadi.');multi(15,'3.14 matnini chiqaradigan ifodalar.',['f"{3.14159:.2f}"','str(3.14)','f"{3.14159:.1f}"','f"{3.14159:.3f}"'],['f"{3.14159:.2f}"','str(3.14)'],'Ikki kasr xonasi.');miss(15,'Formatlangan satr prefiksi.','x = 5\nprint(___"Ball: {x}")','f','f prefiksi ifodalarni hisoblaydi.')
out(16,'print("A\\nB")\nprint(len(r"\\n"))');tf(16,'\\n odatiy satrda yangi qator belgisini bildiradi.',True,'Escape belgi.');multi(16,'Escape belgilari haqida to‘g‘ri fikrlar.',['\\n yangi qator','\\t tabulyatsiya','\\n oddiy ikki belgi (raw bo‘lmagan satrda)','r prefiksi satrni songa aylantiradi'],['\\n yangi qator','\\t tabulyatsiya'],'Escape maxsus belgilarni beradi.');miss(16,'Yangi qator escape ketma-ketligini yozing.','print("A___B")','\\n','\\n yangi qator.')
# exact expected outputs from reference scripts

def prob(t,title,desc,code,inputs):
 tests=[]
 for inp in inputs:
  lines=iter(inp.splitlines()); f=io.StringIO()
  with contextlib.redirect_stdout(f):exec(code,{'input':lambda:next(lines)})
  tests.append({'input':inp,'output':f.getvalue().removesuffix('\n')})
 ps.append(dict(id=f'P{len(ps)+1:02}',topic=t,title=title,description=desc,tests=tests,solution=code,points=1000+500*(len(ps)//7),difficulty=['Oson','O‘rta','Murakkab'][len(ps)//7]))
prob(1,'Birinchi dastur','Ikki qatorda aynan Salom va Python matnlarini chiqaring. Kirish yo‘q.','print("Salom")\nprint("Python")',[''])
prob(2,'Ajratgich','Uchta satr alohida qatorda beriladi. Ularni bitta qatorda / bilan ajratib chiqaring.','a=input()\nb=input()\nc=input()\nprint(a,b,c,sep="/")',['A\nB\nC','12\n05\n2026','olma\nnok\nuzum'])
prob(2,'Yulduzli chiziq','n butun soni (1–40) beriladi. n ta yulduzni bitta qatorda chiqaring.','n=int(input())\nprint("*"*n)',['4','1','20'])
prob(3,'Izohli dastur','Kirishda bitta ism bor. Kodda kamida bitta # izoh yozing va Salom, ism shaklida chiqaring.','# Salomlashish\nism=input()\nprint("Salom,",ism)',['Ali','Madina','Aziz'])
prob(4,'Taksi','Masofa km da butun son. Boshlang‘ich to‘lov 6000, har km 2500. Jami to‘lovni son ko‘rinishida chiqaring.','n=int(input())\nprint(6000+n*2500)',['3','0','12'])
prob(5,'Almashtirish','Ikki butun son alohida qatorda beriladi. Ularni almashtirilgan tartibda bitta bo‘sh joy bilan chiqaring.','a=int(input())\nb=int(input())\na,b=b,a\nprint(a,b)',['3\n8','-5\n0','17\n17'])
prob(7,'Tur nomi','Kiritilgan satrni float turiga aylantiring va type() natijasini chiqaring.','x=float(input())\nprint(type(x))',['3.5','7','-2.1'])
prob(8,'Butun qism','Kasr son beriladi. int orqali butun qismni chiqaring.','print(int(float(input())))',['3.99','-2.7','0.25'])
prob(8,'O‘rtacha','Uchta butun son alohida qatorda. O‘rtachasini round yordamida 2 kasr xonasigacha yaxlitlab chiqaring.','a=int(input())\nb=int(input())\nc=int(input())\nprint(round((a+b+c)/3,2))',['1\n2\n4','10\n20\n30','-3\n0\n2'])
prob(9,'Bo‘linma va qoldiq','Ikki butun son a va b alohida qatorda, b nol emas. Butun bo‘linma va qoldiqni bitta qatorda chiqaring.','a=int(input())\nb=int(input())\nprint(a//b,a%b)',['17\n5','-7\n2','100\n9'])
prob(9,'Ildiz','Manfiy bo‘lmagan butun son beriladi. math.sqrt yordamida ildizni chiqaring.','import math\nprint(math.sqrt(int(input())))',['144','81','0'])
prob(10,'Juftlik','Butun son beriladi. Juft bo‘lsa True, aks holda False chiqaring.','n=int(input())\nprint(n%2==0)',['12','7','-4'])
prob(11,'Ikkinchi belgi','Kamida ikki belgili p satri beriladi. 1-indeksdagi belgini chiqaring.','p=input()\nprint(p[1])',['Python','MIRAE','01234'])
prob(11,'Chegaralar','Bo‘sh bo‘lmagan satrning birinchi va oxirgi belgilarini bir bo‘sh joy bilan chiqaring.','p=input()\nprint(p[0],p[-1])',['Salom','A','0123'])
prob(12,'3:8 kesim','Kamida 8 belgili satr beriladi. 3-indeksdan 8-indeksgacha (8 kirmaydi) kesimni chiqaring.','p=input()\nprint(p[3:8])',['ABCDEFGHIJ','0123456789','MiraeAcademy'])
prob(12,'Teskari satr','Satrni teskari tartibda chiqaring.','print(input()[::-1])',['salom','12345','kiyik'])
prob(13,'Ismni tozalash','Kirishda boshida yoki oxirida bo‘sh joy bo‘lishi mumkin bo‘lgan ism. strip va title yordamida tozalab chiqaring.','print(input().strip().title())',['  aLI valiYEV  ','madina','  mirae academy'])
prob(14,'To‘liq ism','Ism va familiya alohida qatorda. Ularni bitta bo‘sh joy bilan birlashtiring.','a=input()\nb=input()\nprint(a+" "+b)',['Ali\nValiyev','Madina\nKarimova','Aziz\nAliyev'])
prob(15,'Narx formati','Kasr son beriladi. Uni f-satr bilan aynan ikki kasr xonasida chiqaring.','x=float(input())\nprint(f"{x:.2f}")',['3.14159','7','-2.567'])
prob(16,'Ikki qator','Ism kiritiladi. Birinchi qatorga Salom, ikkinchisiga ismni chiqaring. Escape belgisi va bitta print ishlatish tavsiya qilinadi.','a=input()\nprint("Salom\\n"+a)',['Ali','Madina','Mirae'])
Path('bank.json').write_text(json.dumps({'topics':[{'id':i+1,'title':t['title'],'source':t['id']} for i,t in enumerate(lessons)],'questions':qs,'problems':ps},ensure_ascii=False,indent=2))
print(len(qs),len(ps))
