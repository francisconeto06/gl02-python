%ajuste 2 gaussianas

function [fimin, GG]= fGauss2(x,F, m1, m2)
  dx= x(2)-x(1); Ndx= length(x);
  S= 10; N= sum(F);
  C= N*dx/(sqrt(2*pi)*S);

  z1= (x- m1)/S; z2= (x- m2)/S;
  %G= C*[fi* exp(-z1.*z1/2) + (1-fi)* exp(-z2.*z2/2)];
  G1= C*exp(-z1.*z1/2); G2= C* exp(-z2.*z2/2);
  fi= .1:.05:.95; Nfi= length(fi);
  DFG= zeros(Nfi,1);
  for n= 1:Nfi
    G= fi(n)*G1+ (1-fi(n))*G2;
    DFG(n)= mean((F-G).*(F-G))
  endfor
  [DFGmin, nmin]= min(DFG);
 fimin= fi(nmin);
 GG= [x;G1; G2]';

 endfunction

