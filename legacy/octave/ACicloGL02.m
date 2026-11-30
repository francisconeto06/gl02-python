%modelo GL0.2 para ciclo diario Global ceu claro

%Program ACicloGL02: Daily cycle of UVVISNIR + IRS for a chosen place
%STdard atmospheric profile

pkg load netcdf    %ativa leitor netcdf
addpath ('subDvar')
% ====================== ESCOLHE LOCAL e DIA ================
opmapa1=1;   %geral 3 mapas com locais
opmapa2=1;   %regiao do local escolhido
opmapa= [opmapa1 opmapa2];
if sum(opmapa)>0
  disp('le mapa');
  mapa1= load('Americas0.txt');
  mapa2= load('Argentina00.txt');
  mapa= [mapa1; NaN NaN; mapa2];
endif
% -------------------------------
anomesdia= 20241215;
[geo, lugar]= fEscolhaLocal(opmapa1, mapa);

    ID= geo(1);
    latitude= geo(2); longitude= geo(3);
    zoo= .4*(geo(4)<=0) + 1e-3*geo(4)*(geo(4)>0);  %zoo em km

% -- adquire params.atmos. e superf. -------
Rsupvis= 0.1;
Dvar= fDvar(anomesdia, geo, lugar, mapa, opmapa);

% ======== calcula ciclo diario
%DL= [anomesdia latitude longitude];
%DSup= Rsupvis;
%DAt= [zoo Pmed w];

[GL02, UTCx]= fCicloGL02b(Dvar);

%GL02= [UTC muo GLoo GLuvnir GLirs GLo];
utc= GL02(:,1); muo= GL02(:,2); GLoo= GL02(:,3);
GLuvnir= GL02(:,4); GLirs= GL02(:,5); GLo= GL02(:,6);

% =======  FIGURA CICLO ===============================
Psup= Dvar(21); Rs= Dvar(41)- .03; w= Dvar(24); Pmed= Dvar(25);

figure(10); clf
cycoo= plot(utc, GLoo, '-sm', 'MarkerSize', 3); hold on
cyco= plot(utc, GLo, '-sk', 'MarkerSize', 3); hold on
cyc1= plot(utc, GLuvnir, '-sc', 'MarkerSize', 3); hold on
cyc2= plot(utc, GLirs, '-sg', 'MarkerSize', 3); hold on
plot(UTCx(1),0, 'sr'); hold on
plot(UTCx(2), 0, 'sr'); hold on
title(['GL Daily Cycle - ' num2str(anomesdia)], 'FontSize', 13);
legend([cycoo cyco cyc1 cyc2], 'TOA', 'Global', 'UVNIR', 'IRS');
xlabel('time UTC (hour)', 'FontSize', 12);
ylabel('irradiance (W m-2)', 'FontSize', 12);
too= 1;
% -----
to= too+1;
latlon= ['[LAT, LON]= [' num2str([latitude longitude]) ']'];
text(to, 1250, lugar, 'FontSize', 13); hold on
text(to, 1150, latlon); hold on
text(to, 1100, ['altitude Z ' num2str(zoo) ' km' ]); hold on
text(to, 1050, ['pressao Psup ' num2str(Psup) ' hPa']); hold on
text(to, 1000, ['surface refl. Rs  ' num2str(Rs)]); hold on
text(to,  950, ['aguaprec ' num2str(w) ]); hold on
text(to,  900, ['Pmedia  ' num2str(Pmed)]); hold on

axis([too 24 0 1400])
grid

% =============== fim programa CicloG02 ============================



