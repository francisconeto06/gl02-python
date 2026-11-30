%Ciclo anual irrad diaria no topo

function GH= fCicloAnualGo(ano, lat)

Soo= 1361;
fev= 28+ (mod(ano,4)==0);
diasmes= [0 31 fev 31 30 31 30 31 31 30 31 30 31];
diaj0= cumsum(diasmes);

Go= H = zeros(diaj0(end),1);
for mes= 1:12;
  for dia= 1:diasmes(mes+1)
    diajul= diaj0(mes)+dia;
    anomesdia= ano*1e4+mes*100+dia;
    astro= fastrododia(anomesdia);
    delta= astro(1); DoD2= astro(3);
    So= Soo*DoD2;
    CD= cos(delta); SD= sin(delta); CL= cosd(lat); SL= sind(lat);
    HH= atan(-SL*SD/(CL*CD+eps));
    H(diajul)= pi/2 - HH;
    Go(diajul)= (So/pi)*(CD*CL + SD*SL*H(diajul));
  endfor
endfor
GH= [Go H];
endfunction
