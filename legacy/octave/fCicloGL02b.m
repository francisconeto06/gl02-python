%funcao Ciclo Diario GLo

%function [Xout, UTCx]= fCicloGL02b(DL, DSup, DAt, Dvar);
function [Xout, UTCx]= fCicloGL02b(Dvar);
% ----- local data
anomesdia= Dvar(11);
latitude= Dvar(2); longitude= Dvar(3); zoo= Dvar(4);
Psup= Dvar(21); O3= Dvar(31); w= Dvar(24); Pmed= Dvar(25);
Rpvis= Dvar(41);
% ------
delta= Dvar(12); dt= Dvar(13); D2Do= Dvar(14);

%Souvnir= 757; Soirs= 572.9;
Souvnir= sum(Dvar(16:18)); Soirs= Dvar(19);
So= [757 568];
                                %So= So+ [20 0];  %correção? adaptacao?
S= So* D2Do;
Omega= 2*pi/24;
  UTC= [1:.5:24]'; Nt= length(UTC);
  G= zeros(Nt+2,2);  % UVNIR e IRS

  % --------------------------------------------------
  zo= zoo; Rs= Rpvis - .03;
  po= 1018; Ap= 1.0158; Bp= 0.0927; Cp=  0.0182;  %MLW
  p= po/(Ap + Bp*zo + Cp*zo*zo);   %zo in km

  %ou: p= Psup se usarmos o campo eta
  % --------------------------------------------------

  Kt= Rp= As = Wt = zeros(Nt,1); muo= zeros(Nt,1);

  for t=1:Nt
    tsolar= UTC(t)+(longitude/15) + dt;
    h= Omega*(12- tsolar);
    mu = cos(delta)*cosd(latitude)*cos(h) + sin(delta)*sind(latitude);
    if mu>0
      Ktbis= fKtuvnirbis(mu, Dvar);
      Kt(t)= Ktbis(1); Rp(t)= Ktbis(2); As(t)= Ktbis(3);
      Wt(t) = fKtirs2(mu, Dvar);
      muo(t)= mu;
    endif
  endfor    % ciclo

  ha= acos(- tan(delta)*tand(latitude));
  UTC12= 12 - longitude/15 - dt;
  UTCrise= UTC12 - ha/Omega; UTCdown= UTC12+ ha/Omega;

  GLuvnir= S(1)*muo.*Kt;
  GLirs= S(2)*muo.*Wt;

  GLuvnir= [GLuvnir; 0;0]; GLirs= [GLirs; 0;0]; muo=[muo; 0;0];
    utc= [UTC; UTCrise; UTCdown];
    [utc, i]= sort(utc);
    GLuvnir= GLuvnir(i); GLirs= GLirs(i);
    muo= muo(i);
    GLoo= muo*sum(S);
    GLo= GLuvnir + GLirs;

  Xout= [utc muo GLoo GLuvnir GLirs GLo];
  UTCx= [UTCrise UTCdown];
endfunction
% ==================== funcoes Ktbis e Ktirs

    function Ktbis= fKtuvnirbis(mu, Dvar)
    % -----------------------------
    p= Dvar(21); Rs= Dvar(41)-.03;
    eta= p/1000;
    z= 14.757 - 22.330*eta + 7.7401 *eta*eta ;   %MLW
        % calculo Kto
        Aa= 0.342; Ba= 21.7; Ca= -3.28;
        As= Aa/(1 + Ba*mu + Ca*mu*mu);

        Ar= .353+ .099*eta;
        beta= 5.369; alfa= -0.860;  Br= beta*eta^alfa;
        Cr= 1.309*eta^3 - 3.530* eta^2 + 3.216*eta - 0.915;
        Rp= Ar/(1+ Br*mu + Cr*mu*mu);

        Kto= 1 - Rp - As;
        % -----------------------------
        % calculo Kt

        Bmed= -.334; Cmed= .171; Az= 0.102 - 0.008*z;  %z em km
        Ra= Az/(1+ Bmed*mu + Cmed*mu*mu);

        Ktuvnir= Kto/(1 - Rs * Ra);
        Ktbis= [Ktuvnir Rp As];
    % -----------------------------
    endfunction


% =============================================
    function Ktirs= fKtirs2(mu, Dvar)
    % --------------------------------
    w=Dvar(24); Pmed=Dvar(25); Soirs= Dvar(19);
    F= 2.5;   %coef Fowle

    wef= w/mu;
    wb= 1;  %limite entre weak e strong
    P= Pmed;  %hPa
    % ---------------------------------

    CC= [5.32   30.6   50.5   25.3; ...
         0     -2.48   91.6   46.9];

    UU= [sqrt(wef)*P^0.265    1     log10(wef)     log10(P)];

    %DS1= kapa1*sqrt(wef)*P^0.265 + alfa1+ beta1*log10(wef) + gama1*log10(P);
    DS1= sum(CC(1,:).*UU);

    %DS2= kapa2*sqrt(wef) + alfa2+ beta2*log10(wef) + gama2*log10(P);
    DS2= sum(CC(2,:).*UU);

    DeltaSo= DS1*(wef<wb) + DS2*(wef>=wb) + F*w;
    Soirs= Dvar(19);  %0.8-3 mic
    %So --> 800 nm: 767.7  -->  3000 nm: 1340.6
    Ktirs= 1 - DeltaSo/Soirs;

  endfunction

% ===========================================
