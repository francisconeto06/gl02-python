%ProcuraCClaro e ilustra ciclo diario
%Programa GLxGCClaro

pkg load netcdf    %ativa leitor netcdf
addpath ('subDvar')
ano = 2020; anostr= num2str(ano);

dirDados= 'DADOS\';

% ============================================================================
%BLOCO OPCAO DE ESTACAO
%Nota: este bloco do programa será adaptado para optar por mais de um conjunto
%de estacoes (Brasil, Argentina, Chile)

% ----------------
%INMET
IDsite= [30403 30414 30423 30427 30468 30204 30231 30544 30275 30334 ...
         30353 30312 30351 30229 30372 30223 30451 30396 30780 30456];
IDLocal= [801 802 803 804 809 826 840 879 807 821 ...
          835 823 820 705 716 725 713 726 744 728];
nomesite= ...
{'01. PAlegre'; '02. RGrande'; '03. SMaria'; '04. Santana Liv.'; '05. Uruguaiana'; ...
 '06. Alegrete'; '07. Bento Goncalves'; '08. Canela'; '09. Curitiba'; '10. J. Tavora'; ...
 '11. Maringa'; '12. I. Martins'; '13. Marechal Rondon'; '14. Bauru'; '15. Ourinhos'; ...
 '16. Avare'; '17. Sorocaba'; '18. Piracicaba'; '19. Braganca Paulista'; '20. Taubate'};

nomesite
numsite= input('escolha nsite 01 a 20: ');
% ---------------------------------------------------
arq= [dirDados 'GxGL' num2str(ano) 'sites01a20.bin'];
fid= fopen(arq, 'r');
A= fread(fid, 'float32');
Ndata= length(A); Nlins= Ndata/(100*20);
GxGL= reshape(A, [Nlins,100,20]);
clear A

% ============================================================================
%BLOCO PROCESSAMENTO
IDs= GxGL(1,1,:);
ID= IDsite(numsite); nome= char(nomesite(numsite)); nome= nome(5:end);
sitio= [num2str(ID) ' - ' nome];
tID= find(IDs==IDsite(numsite));

Linea1= GxGL(1,:,tID);
Matriz= squeeze(GxGL(2:end,:,tID));
Matriz(Matriz<0)=0; %Matriz(Matriz>400)=0;
Ndias= length(Matriz(:,1));

%Kt ao longo do ano
G= Matriz(:,1); GL12= Matriz(:,2); GLcic= Matriz(:,3); Go= Matriz(:,4);

Gh= Matriz(:,5:28); GLh= Matriz(:,29:92);
tGh= Linea1(5:28);  tGLh= Linea1(29:92);
Kt=1000*G./Go;
[ss, ii]= sort(Kt);
uu= [ss, ii]; vv= flipud(uu);
Kt10day= round(vv(1:10, :));
disp(Kt10day);

% -------------- ciclo anual de Go, G, Kt -----------------------------
    figure(11); clf
    q1= plot(Go, '-m'); hold on
    q2= plot(G, '-k'); hold on
    q3= plot(Kt, '-b'); hold on
    plot(Kt10day(:,2), Kt10day(:,1), 'sk', 'MarkerFaceColor', 'c'); hold on
    legend([q1 q2 q3], 'Go topo', 'G surface', 'Kt * 1000', ...
    'Location', 'SouthEast');
    text(10,750, sitio); hold on
    title([anostr ' - Annual cycle of basic variables']);
    xlabel('julian day');
    axis([0 370 0 800])
    grid
% -------------- 8 ciclos diarios maiores Kt --------------------------
for nfig= 12:13
  switch nfig
    case 12
      Day= [1 2 3 4];
    case 13
      Day= [5 7 8 10];
  endswitch
      % -----------------------------------------------------------------
      figure(nfig); clf %ciclos diarios
      for i=1:4
        subplot(2,2,i)
        j= Day(i);
        diajul= Kt10day(j,2); daystr= num2str(diajul); Kt= Kt10day(j,1)/1000;
        Ghh= Gh(diajul,:); GLhh= GLh(diajul,:);
        q1= plot(tGh-.5, Ghh, 'sk', 'MarkerSize', 4); hold on
        stairs(tGh-1, Ghh, 'k'); hold on
        q2= plot(tGLh, GLhh, 'sr', 'MarkerSize',3); hold on
        if i==1
          legend([q1 q2], 'INMET', 'GL 1.2', 'Location', 'NorthWest')
          text(1, 900, sitio, 'FontSize', 12); hold on
        endif
        text(1,780, ['Kt ' num2str(Kt)]); hold on
        title(['julian day ' daystr ' - ' anostr]);
        xlabel('time UTC');
        axis([0 24 0 1200])
        grid
        % -----------------------------------------------------------------
    endfor
endfor %nfig

% ----------------- ciclo diario incluindo GL02  (Kt maior do ano)  -------
Kt= Kt10day(1,1)/1000; diajul= Kt10day(1,2);
   dia0= [0 31 59 90 120 151 181 212 243 273 304 334];
   diasmes= [31 28+(mod(ano,4)==0) 31 30 31 30 31 31 30 31 30 31];
   diajul0= [0 cumsum(diasmes)];
   mes= sum(diajul>diajul0); dia= diajul-diajul0(mes);
   anomesdia= ano*1e4+ mes*100+ dia;

Lista= load('AListaUnicaCompleta_202506.txt');
tt= find(Lista(:,1)== ID); lugar= nome;
geo= Lista(tt,:);

opmapa= [0 0]; mapa= [0 0];
Dvar= fDvar(anomesdia, geo, lugar, mapa, opmapa);
[GL02, UTCx]= fCicloGL02b(Dvar);

%GL02= [UTC muo GLoo GLuvnir GLirs GLo];
utc= GL02(:,1); muo= GL02(:,2); GLoo= GL02(:,3);
GLuvnir= GL02(:,4); GLirs= GL02(:,5); GLo= GL02(:,6);
% -------------
Psup= Dvar(21); Rs= Dvar(41)- .03; w= Dvar(24); Pmed= Dvar(25);
% -------------

figure(10); clf
gris= .6*[1 1 1];
cycoo= plot(utc, GLoo, '-sm', 'MarkerSize', 3); hold on
cyco= plot(utc, GLo, '-sk', 'MarkerSize', 3); hold on
cyc1= plot(utc, GLuvnir, '-sc', 'MarkerSize', 3); hold on
cyc2= plot(utc, GLirs, '-sg', 'MarkerSize', 3); hold on
plot(UTCx(1),0, 'sr'); hold on
plot(UTCx(2), 0, 'sr'); hold on

      Ghh= Gh(diajul,:); GLhh= GLh(diajul,:);
      q1= plot(tGh-.5, Ghh, 's', 'MarkerSize', 4, 'MarkerFaceColor', gris); hold on
      stairs(tGh-1, Ghh, 'Color', gris); hold on
      q2= plot(tGLh, GLhh, 'sr', 'MarkerSize',3); hold on

title(['GL Daily Cycle - ' num2str(anomesdia)], 'FontSize', 13);
legend([cycoo cyco cyc1 cyc2 q1 q2], 'TOA', 'GL0.2', 'UVNIR', 'IRS', 'INMET', 'GL1.2');
xlabel('time UTC (hour)', 'FontSize', 12);
ylabel('irradiance (W m-2)', 'FontSize', 12);
too= 6;
% -----
to= too+1;
latlon= ['[LAT, LON]= [' num2str([geo(2) geo(3)]) ']'];
text(to, 1200, sitio, 'FontSize', 13); hold on
text(to, 1100, ['Kt ', num2str(Kt)]); hold on
text(to, 1050, latlon); hold on
text(to, 1000, ['altitude Z ' num2str(geo(4)) ' m' ]); hold on
text(to,  950, ['pressao Psup ' num2str(Psup) ' hPa']); hold on
text(to,  900, ['surface refl. Rs  ' num2str(Rs)]); hold on
text(to,  850, ['aguaprec ' num2str(w) ]); hold on
text(to,  800, ['Pmedia  ' num2str(Pmed)]); hold on

axis([too 24 0 1400])
grid







