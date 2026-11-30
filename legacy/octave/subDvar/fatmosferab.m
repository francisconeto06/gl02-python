function Datm= fatmosferab(dirCB, Dvar, Pic, lugar, mapa, opmapa)  % Po O3 W Pmed

anomesdia= Dvar(11); amdstr= num2str(anomesdia);
messtr= amdstr(5:6);
Lat= Dvar(2); Lon= Dvar(3);
tipoarq= [1 1 2 2];  % bin bin nc nc

for parametro= 1:4
  switch parametro
    case 1  %pressure
      %pressao= Pra(35); Gasbase(:,:,1)= pressao;
      NL= Pic(2); NC= Pic(3); fator= Pic(1);
      Lat1= Pic(4); Lat2= Pic(5); dLat= Pic(6);
      Lon1= Pic(7); Lon2= Pic(8); dLon= Pic(9);
      arq1= ['Po\PoETA_clim_' messtr '.bin'];
      variavel= 'pressup';
      titulo= ['surface pressure (hPa) - month ' messtr];

    case 2   %ozone
      NL= Pic(12); NC= Pic(13); fator= Pic(11);
      Lat1= Pic(14); Lat2= Pic(15); dLat= Pic(16);
      Lon1= Pic(17); Lon2= Pic(18); dLon= Pic(19);
      arq1= ['O3\ozone_omi_clim_' messtr '.bin'];
      variavel= 'ozone';
      titulo= ['ozone (cm-atm) - month ' messtr];

    case 3  %agua precipitavel
      NL= Pic(22); NC= Pic(23); fator= Pic(21);
      Lat1= Pic(24); Lat2= Pic(25); dLat= Pic(26);
      Lon1= Pic(27); Lon2= Pic(28); dLon= Pic(29);
      arq1= ['W2\aguaPrecs.' messtr '.nc'];  %arqs. Hallan
      variavel= 'water';
      titulo= ['precipitable water (g.cm-2) - month ' messtr];
      %arq1= ['W2o\w2_merra2_clim_' messtr '.bin']; %arqs Anthony

    case 4  %pressao media (ponderada com H2Ov)
      NL= Pic(32); NC= Pic(33); fator= Pic(31);
      Lat1= Pic(34); Lat2= Pic(35); dLat= Pic(36);
      Lon1= Pic(37); Lon2= Pic(38); dLon= Pic(39);
      arq1= ['PMEDIA\presMedia.' messtr '.nc'];
      variavel= 'pressure';
      titulo= ['weighted pressure (hPa) - month ' messtr];
  endswitch
  disp(['abre ' arq1]);
  arq= [dirCB  arq1];
  leitura= tipoarq(parametro);
  switch leitura
    case 1
      fid= fopen(arq, 'r');
      A= fread(fid, 'int16');
      B= reshape(A, [NL,NC]);
      if parametro==2  %ozonio
        Z= abs(fator*flipud(B));
        Lat1= Pic(15); Lat2= Pic(14); dLat= -dLat; %inversao latitudes
      else              %pressao Po
        Z= fator*B;
      endif
    case 2
      xx= ncread(arq, variavel);
      Z= xx';
  endswitch

lin= floor((Lat - Lat1)/dLat)+1;
col= floor((Lon - Lon1)/dLon)+1;
%Datm(parametro)= Z(lin, col);

y= (Lat1:dLat:Lat2);  x= (Lon1:dLon:Lon2);
[X, Y]= meshgrid(x,y);
Datm(parametro)= interp2(X,Y,Z, Lon,Lat);
% ==============
if opmapa>0
  LonLat=[Lon Lat];
  U= fatmosmapa(parametro, X,Y,Z, LonLat, lugar, mapa, titulo);
endif
% ------------------------------------
endfor   %parametro

disp(Datm);

endfunction
