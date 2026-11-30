%gera o vetor Dvar informacao input para
%modelo GL0.2 de ciclo diario Global ceu claro

function Dvar= fDvar(anomesdia, geo, lugar, mapa, opmapa)
Rsupvis= 0.1;
% =========== modulo gerencial ==============================

    ID= geo(1);
    latitude= geo(2); longitude= geo(3);
    zoo= .4*(geo(4)<=0) + 1e-3*geo(4)*(geo(4)>0);  %zoo em km

% =====  MODULO GERENCIAL
dirCB= 'CAMPOSBASE\';
X= load('DvarGL02.txt');
Pic= load('PicGL02.txt');

Dvar= zeros(50,1);
nvar= X(:,1); Dvar(nvar)= X(:,2);
Dvar(1:5)= geo';
Dvar(4)= .4*(geo(4)<=0) + 1e-3*geo(4)*(geo(4)>0);  %zoo em km
Dvar(11)= anomesdia;
% ----------------------------------------------
Dast= fastrododia(anomesdia);
declin= Dast(1); Deltat= Dast(2); D2Do= Dast(3);
Dvar(12:14)= Dast;
Dvar(15:19)= Dvar(15:19)*D2Do; %correcao distancia sol-terra
% ----------------------------------------------
Datm= fatmosferab(dirCB, Dvar, Pic, lugar, mapa, opmapa);
Psup= Datm(1); O3= Datm(2); w= Datm(3); Pmed= Datm(4);
Dvar(21)= Psup; Dvar(24)= w; Dvar(25)= Pmed; Dvar(31)= O3;

Dsup= fsuperficieb(dirCB, Dvar, Pic);
Rpvis= Dsup; Dvar(41)= Rpvis; Rs= Dvar(41) - .03;
% ======== fim modulo gerencial

endfunction


