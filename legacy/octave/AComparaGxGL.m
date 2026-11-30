%Representa G x GL

close all
clear all
clc
% ===========================================================
ano = 2020; anostr= num2str(ano);

arq= ['DADOS\GxGL' num2str(ano) 'sites01a20.bin'];
fid= fopen(arq, 'r');
A= fread(fid, 'float32');
Ndata= length(A); Nlins= Ndata/(100*20);
GxGL= reshape(A, [Nlins,100,20]);
clear A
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

% ==========================================================
IDs= GxGL(1,1,:);
ID= IDsite(numsite); nome= char(nomesite(numsite)); nome= nome(5:end);
sitio= [num2str(ID) ' - ' nome];
tID= find(IDs==IDsite(numsite));

Linea1= squeeze(GxGL(1,:,tID));
Matriz= squeeze(GxGL(2:end,:,tID));
Matriz(Matriz<0)=0; Matriz(Matriz>400)=0;
Ndias= length(Matriz(:,1));

%representa GL x G
G= Matriz(:,1); GL12= Matriz(:,2); GLcic= Matriz(:,3);

Gh= Matriz(:,5:28); GLh= Matriz(:,29:92);
E= zeros(Ndias,64); E(GLh>0)=1; nGL= sum(E,2);

% ----------------------------------------------------
EG= G; EG(G>0)=1; EGL= GL12; EGL(GL12>0)=1; EGG= EG.*EGL;
G1= G(EGG==1); GL1= GL12(EGG==1);  %apenas valores >0

DG1= GL1- G1; M1= round(mean(DG1)); S1= round(std(DG1));
outLm= find(DG1<(M1-2*S1)); outLp= find(DG1>(M1+2*S1)); outL1= [outLm' outLp'];
DG1f= DG1; DG1f(outL1)= -999; DG1f= DG1(DG1f>-900);
M1f= round(mean(DG1f)); S1f= round(std(DG1f));
% ---- interpolacao entre medias a cada 50 Wm-2

G1f= G1; G1f(outL1)= -999;   G1f= G1(G1f>0);
GL1f=GL1; GL1f(outL1)= -999; GL1f= GL1(GL1f>0);

Gm= GLm = [];
for i= 1:8
  x1= 50*(i-1); x2= 50*i;
  tm= find(G1f>x1 & G1f<=x2);
  if length(tm)>2
    Gm= [Gm; mean(G1f(tm))]; GLm= [GLm; mean(GL1f(tm))];
  endif
endfor

a= sum(Gm.*GLm)/sum(Gm.*Gm); a= round(a*1000)/1000;
DGint= GL1f/a - G1f;
Mint= round(mean(DGint)); Sint= round(std(DGint));


EGLc= GLcic; EGLc(GLcic>0)=1; EGGc= EG.*EGLc;
G2= G(EGGc==1); GLc2= GLcic(EGGc==1); %apenas valores >0
DG2= GLc2- G2; M2= round(mean(DG2)); S2= round(std(DG2));
nnGL= nGL(EGGc==1);
outLm= find(DG2<(M2-2*S2)); outLp= find(DG2>(M2+2*S2)); outL2= [outLm' outLp'];
DG2f= DG2; DG2f(outL2)= -999; DG2f= DG2(DG2f>-900);
M2f= round(mean(DG2f)); S2f= round(std(DG2f));


figure(1); clf
subplot(2,1,1)

plot(G1,GL1, 'sk', 'MarkerSize', 3); hold on
q2= plot(G1(outL1), GL1(outL1), 'sm', 'MarkerSize', 3, 'MarkerFaceColor', 'm'); hold on
plot([0 400], [0 400], '--k'); hold on
plot([0 400], a*[0 400], '-r', 'LineWidth', .75); hold on
q1= plot(Gm, GLm, 'sr', 'MarkerSize', 4, 'MarkerFaceColor', 'r'); hold on

legend([q1 q2], '50 Wm-2 intervals', 'outlier', 'Location', 'SouthEast');
text(10, 350, sitio, 'FontSize', 12); hold on
text(10, 300, ['all data ' num2str(M1) '\pm' num2str(S1)]); hold on
text(10, 280, ['filtered ' num2str(M1f) '\pm' num2str(S1f)]); hold on
text(10, 250, ['GL = ' num2str(a) ' * G'], 'Color', 'r'); hold on
text(10, 230, ['[M S] = [' num2str([Mint Sint]) ']'], 'Color', 'r'); hold on
title(['Daily mean irradiances GL x G - year ' num2str(ano)]);
xlabel('G measured (Wm-2)'); ylabel('GL chart (Wm-2)');
axis([0 400 0 400]);
grid

subplot(2,1,2)

q0= plot(G2,GLc2, 'sk', 'MarkerSize', 3); hold on
t1= find(nnGL>=20);
q1= plot(G2(t1), GLc2(t1), 'sk', 'MarkerFaceColor', 'c', 'MarkerSize', 3); hold on
t2= find(nnGL>=30);
q2= plot(G2(t2), GLc2(t2), 'sk', 'MarkerSize', 3, 'MarkerFaceColor', 'b'); hold on
t3= find(nnGL>=40);
q3= plot(G2(t3), GLc2(t3), 'sk', 'MarkerSize', 3, 'MarkerFaceColor', 'y'); hold on
q4= plot(G2(outL2), GLc2(outL2), 'sm', 'MarkerSize', 3, 'MarkerFaceColor', 'm'); hold on
plot([0 400], [0 400], '--k'); hold on

legend([q0 q1 q2 q3 q4], '<20 images', '20-30', '30-40', '>40', 'outlier', ...
        'Location', 'SouthEast');
text(10, 300, ['all data ' num2str(M2) '\pm' num2str(S2)]); hold on
text(10, 280, ['filtered ' num2str(M2f) '\pm' num2str(S2f)]); hold on

xlabel('G measured (Wm-2)'); ylabel('GL daily cycle (Wm-2)');
axis([0 400 0 400]);
grid
% ------------------------------------------------------
figure(3); clf
gris= .6*[1 1 1];
dx= 5; x= -50:dx:50;
freqDG= hist(DG1,x);
m1= mean(DG1); s1= std(DG1); N1= length(DG1);
z1= (x - m1)/s1;
F1= N1*dx* exp(- z1.*z1/2)/(s1*sqrt(2*pi));
% ---------------------------------------
t= find(abs(DG1-m1)<= 2*s1); DG2= DG1(t);
m2= mean(DG2); s2= std(DG2); N2= length(DG2);
z2= (x- m2)/s2;
F2= N2*dx* exp(- z2.*z2/2)/(s2*sqrt(2*pi));
% ---------------------------------------

bar(x,freqDG, 'facecolor', 'c', 'edgecolor', 'c'); hold on
plot(x, F1, '-s', 'Color', gris, 'MarkerSize', 4); hold on
plot(x,F2, '-skb', 'MarkerSize', 4); hold on

xo= -50;
xlabel('DG = GL - G (Wm-2)');
text(xo, 43, anostr); hold on
text(xo, 40, sitio); hold on

mm1= num2str(round(m1)); ss1= num2str(round(s1));
mm2= num2str(round(m2)); ss2= num2str(round(s2));
text(xo, 30, [mm1 '\pm' ss1]); hold on
text(xo, 25, [mm2 '\pm' ss2], 'Color', 'b'); hold on
title(' Valores diarios - distribuicao de frequencia de desvios')
axis([-60 +60 0 60])

% ==========  ajuste com 2 gaussianas =======================

freqmean= ([0 freqDG]+ [freqDG 0])/2; freqmean= freqmean(2:end);
m1= input('maximo primario   = ');
m2= input('maximo secundario = ');

m1str= num2str(m1); m2str= num2str(m2); sstr= num2str(10);
% -----------------

figure(4); clf
bar(x,freqmean, 'facecolor', 'c', 'edgecolor', 'c'); hold on

  [fi, Gauss2] = fGauss2(x,freqmean, m1, m2);
  u= Gauss2(:,1); G1= Gauss2(:,2); G2= Gauss2(:,3);
  plot(u, fi*G1, '--r'); hold on
  plot(u,(1-fi)*G2, '--r'); hold on
  G= fi*G1+ (1-fi)*G2;
  plot(u, G, '-b'); hold on

text(xo, 50, anostr); hold on
text(xo, 45, sitio); hold on

text(-55, 40, ['[m1 s1] = ' m1str '\pm' sstr]) ; hold on
text(-55, 35, ['[m2 s2] = ' m2str '\pm' sstr]); hold on
text(-55, 30, ['fi =' num2str(fi)]); hold on

title('ajuste com duas gaussianas');
axis([-60 +60 0 60])
grid

