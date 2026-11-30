%Recupera refletancia minima.
%no futuro deverá incluir correcao atmosférica
%em 12.11.205 apenas definimos um valor típico

function Dsup= fsuperficieb(dirCB, Dvar, Pic)

Dsup= 0.09
Dvar(41)= Dsup;
endfunction
