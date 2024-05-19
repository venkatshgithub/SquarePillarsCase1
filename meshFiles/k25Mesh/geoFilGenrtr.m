clear all
close all

%input params
Retau = 544;
kplus = 5;
wbyk=8;
Lx = 8; %adjust this by calculating the number of pillars and equidistant space at the end and beginning
Ly = 2.0;


% % k25 case AMR
% numEleVertP = 3;
% numEleHorzP = 2;
% numEleibwnP = 5;
% numEleSEP = 4;
% numEleVert= 36;
% StrRat=0.3;
% StrRatIbwn=0.15;

% % k25 case coarser
% numEleVertP = 6;
% numEleHorzP = 5;
% numEleibwnP = 11;
% numEleSEP = 7;
% numEleVert= 54;
% StrRat=0.2;
% StrRatIbwn=0.2;

% k25 case finer
numEleVertP = 6;
numEleHorzP = 5;
numEleibwnP = 13;
numEleSEP = 9;
numEleVert= 59;
StrRat=0.2;
StrRatIbwn=0.2;


%k5 case
% numEleVertP = 3;
% numEleHorzP = 2;
% numEleibwnP = 4;
% numEleSEP = 3;
% numEleVert= 42;
% StrRat=0.1;
% StrRatIbwn=0.1;

%evaluation
k=0.05;
w=k*wbyk;
Npillars = Lx/(w);

Spoint = 0.5*w-0.5*k;

fileID = fopen("roughk25Conformfiner.geo",'w');
fprintf(fileID,strcat("// Gmsh project created on ",datestr(now, 'dd/mm/yy-HH:MM'),'\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Point(',num2str(1),') = {0.0, 0.0, 0.0, 1.0};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Point(',num2str(2),') = {0.0, ',num2str(k), ',0.0, 1.0};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Point(',num2str(3),') = {0.0, 2.0, 0.0, 1.0};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Point(',num2str(4),') = {',num2str(Spoint), ', 0.0, 0.0, 1.0};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Point(',num2str(5),') = {',num2str(Spoint),', ',num2str(k),', 0.0, 1.0};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Point(',num2str(6),') = {',num2str(Spoint),' ',', 2.0, 0.0, 1.0};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Point(',num2str(7),') = {',num2str(Spoint+k),', 0.0, 0.0, 1.0};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Point(',num2str(8),') = {',num2str(Spoint+k),', ',num2str(k),', 0.0, 1.0};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Point(',num2str(9),') = {',num2str(Spoint+k),', 2.0, 0.0, 1.0};\n'));
fprintf(fileID,'//+\n');
for np=2:Npillars
    fprintf(fileID,strcat('Point(',num2str((np-1)*6+4),') = {',num2str(Spoint+(np-1)*w),', 0.0, 0.0, 1.0};\n'));
    fprintf(fileID,'//+\n');
    fprintf(fileID,strcat('Point(',num2str((np-1)*6+5),') = {',num2str(Spoint+(np-1)*w),', ',num2str(k), ', 0.0, 1.0};\n'));
    fprintf(fileID,'//+\n');
    fprintf(fileID,strcat('Point(',num2str((np-1)*6+6),') = {',num2str(Spoint+(np-1)*w),', 2.0, 0.0, 1.0};\n'));    
    fprintf(fileID,'//+\n');
    fprintf(fileID,strcat('Point(',num2str((np-1)*6+7),') = {',num2str(Spoint+(np-1)*w+k),', 0.0, 0.0, 1.0};\n'));
    fprintf(fileID,'//+\n');
    fprintf(fileID,strcat('Point(',num2str((np-1)*6+8),') = {',num2str(Spoint+(np-1)*w+k),', ', num2str(k),', 0.0, 1.0};\n'));
    fprintf(fileID,'//+\n');
    fprintf(fileID,strcat('Point(',num2str((np-1)*6+9),') = {',num2str(Spoint+(np-1)*w+k),', 2.0, 0.0, 1.0};\n'));
    fprintf(fileID,'//+\n');
end
fprintf(fileID,strcat('Point(',num2str(np*6+3+1),') = {',num2str(Lx),', 0.0, 0.0, 1.0};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Point(',num2str(np*6+3+2),') = {',num2str(Lx),', ',num2str(k), ', 0.0, 1.0};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Point(',num2str(np*6+3+3),') = {',num2str(Lx),', ',' 2.0, 0.0, 1.0};\n'));
fprintf(fileID,'//+\n');

% Making lines
fprintf(fileID,strcat('Line(1) ', '= {1,2};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Line(2) ', '= {2,3};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Line(3) ', '= {4,5};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Line(4) ', '= {5,6};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Line(5) ', '= {7,8};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Line(6) ', '= {8,9};\n'));
fprintf(fileID,'//+\n');
for np=2:Npillars
    fprintf(fileID,strcat('Line(',num2str((np-1)*4+3),') = {',num2str((np-1)*6+3+1),',',num2str((np-1)*6+3+2),'};\n'));
    fprintf(fileID,'//+\n');
    fprintf(fileID,strcat('Line(',num2str((np-1)*4+3+1),') = {',num2str((np-1)*6+3+2),',',num2str((np-1)*6+3+3),'};\n'));
    fprintf(fileID,'//+\n');
    fprintf(fileID,strcat('Line(',num2str((np-1)*4+3+2),') = {',num2str((np-1)*6+3+4),',',num2str((np-1)*6+3+5),'};\n'));
    fprintf(fileID,'//+\n');
    fprintf(fileID,strcat('Line(',num2str((np-1)*4+3+3),') = {',num2str((np-1)*6+3+5),',',num2str((np-1)*6+3+6),'};\n'));
    fprintf(fileID,'//+\n');
end
fprintf(fileID,strcat('Line(',num2str(np*4+3),') = {',num2str(np*6+3+1),',',num2str(np*6+3+2),'};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Line(',num2str(np*4+3+1),') = {',num2str(np*6+3+2),',',num2str(np*6+3+3),'};\n'));
fprintf(fileID,'//+\n');

lNoStr = np*4+4; %4 indicates the vertical connections
%connections
for np=1:Npillars
    %left
    fprintf(fileID,strcat('Line(',num2str(lNoStr+(np-1)*5+1),') = {',num2str((np-1)*6+3+1-3),',',num2str((np-1)*6+3+1),'};\n'));
    fprintf(fileID,'//+\n');
    fprintf(fileID,strcat('Line(',num2str(lNoStr+(np-1)*5+2),') = {',num2str((np-1)*6+3+2-3),',',num2str((np-1)*6+3+2),'};\n'));
    fprintf(fileID,'//+\n');
    fprintf(fileID,strcat('Line(',num2str(lNoStr+(np-1)*5+3),') = {',num2str((np-1)*6+3+3-3),',',num2str((np-1)*6+3+3),'};\n'));
    fprintf(fileID,'//+\n');
    %right
    fprintf(fileID,strcat('Line(',num2str(lNoStr+(np-1)*5+4),') = {',num2str((np-1)*6+3+2),',',num2str((np-1)*6+3+2+3),'};\n'));
    fprintf(fileID,'//+\n');
    fprintf(fileID,strcat('Line(',num2str(lNoStr+(np-1)*5+5),') = {',num2str((np-1)*6+3+3),',',num2str((np-1)*6+3+3+3),'};\n'));
    fprintf(fileID,'//+\n');
end
fprintf(fileID,strcat('Line(',num2str(lNoStr+np*5+1),') = {',num2str((np-1)*6+3+1+3),',',num2str((np-1)*6+3+1+3+3),'};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Line(',num2str(lNoStr+np*5+2),') = {',num2str((np-1)*6+3+2+3),',',num2str((np-1)*6+3+2+3+3),'};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Line(',num2str(lNoStr+np*5+3),') = {',num2str((np-1)*6+3+3+3),',',num2str((np-1)*6+3+3+3+3),'};\n'));
fprintf(fileID,'//+\n');

totalLineNos = lNoStr+Npillars*5+3;

%making curve loops and plane surfaces: Made based on the observations
% using GUI and repeated the pattern

% To create surfaces inside the troughs

for np=1:Npillars+1
    fprintf(fileID,strcat('Curve Loop(',num2str(np),') = {',num2str(4*Npillars+4+1+(np-1)*5),' ,',num2str(3+(np-1)*4),' ,'...
                                       ,num2str(-4*Npillars-(4+1+1)-(np-1)*5),' ,',num2str(-1-(np-1)*4),'};\n')); % here 4 is the vertical lines per pillar plus 2 lines per boundary
    fprintf(fileID,'//+\n');   
    fprintf(fileID,strcat('Plane Surface(',num2str(np),') = {',num2str(np),'};\n'));
    fprintf(fileID,'//+\n');   
end

% To create surfaces on the top of pillars
for np=1:Npillars
    fprintf(fileID,strcat('Curve Loop(',num2str(np+Npillars+1),') = {',num2str(4*Npillars+(4+1+1)+2+(np-1)*5),' ,',num2str(3+3+(np-1)*4),' ,'...
                                       ,num2str(-4*Npillars-4-1-4-(np-1)*5),' ,',num2str(-1-3-(np-1)*4),'};\n'));
    fprintf(fileID,'//+\n');   
    fprintf(fileID,strcat('Plane Surface(',num2str(np+Npillars+1),') = {',num2str(np+Npillars+1),'};\n'));
    fprintf(fileID,'//+\n');
end


% To create surfaces on the sides of pillars
for np=1:Npillars+1
    fprintf(fileID,strcat('Curve Loop(',num2str(np+2*Npillars+1),') = {',num2str(4*Npillars+(4+1+1)+(np-1)*5),' ,',num2str(3+1+(np-1)*4),' ,'...
                                       ,num2str(-4*Npillars-4-1-2-(np-1)*5),' ,',num2str(-1-1-(np-1)*4),'};\n'));
    fprintf(fileID,'//+\n');   
    fprintf(fileID,strcat('Plane Surface(',num2str(np+2*Npillars+1),') = {',num2str(np+2*Npillars+1),'};\n'));
    fprintf(fileID,'//+\n');
end

totalNoSurf = 3*Npillars+2;

% Defining the physical curves and surfaces
fprintf(fileID,strcat('Physical Curve("periodicX1",',num2str(1),')',' = {1 , 2};\n'));
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Physical Curve("periodicX2",',num2str(2),')',' = {',num2str(Npillars*4+3),', ',num2str(Npillars*4+3+1),'};\n'));    
fprintf(fileID,'//+\n');
fprintf(fileID,strcat('Physical Curve("top",',num2str(3),') = {'));

for np=1:Npillars
    fprintf(fileID,strcat(num2str(Npillars*4+4+3+(np-1)*5),' , ',num2str(Npillars*4+4+5+(np-1)*5),' , '));
end
fprintf(fileID,strcat(num2str(Npillars*4+4+5+3+(np-1)*5),'};\n','//+\n'));
fprintf(fileID,strcat('Physical Curve("bottom",',num2str(4),') = {'));

for np=1:Npillars
    fprintf(fileID,strcat(num2str(Npillars*4+4+1+(np-1)*5),' , ',num2str(3+(np-1)*4),' , ',num2str(Npillars*4+4+4+(np-1)*5),' , ',num2str(5+(np-1)*4),' ,'));
end
fprintf(fileID,strcat(num2str(Npillars*4+4+6+(np-1)*5),'};\n'));
fprintf(fileID,'//+\n');

fprintf(fileID,strcat('Physical Surface("fluid",',num2str(5),')',' = {'));

for nos=1:totalNoSurf
    if nos==totalNoSurf
        fprintf(fileID,strcat(num2str(nos),'};\n')); 
    else
        fprintf(fileID,strcat(num2str(nos),' , ')); 
    end
end
fprintf(fileID,'//+\n');


% Pillar vertical walls
fprintf(fileID,'Transfinite Curve {');

for lno=1:2*Npillars+2
    if lno==2*Npillars+2
        fprintf(fileID,strcat(num2str(1+(lno-1)*2),'} = ',num2str(numEleVertP),' Using Progression 1;'));
    else
        fprintf(fileID,strcat(num2str(1+(lno-1)*2),' , '));
    end
end
fprintf(fileID,'//+\n');


%pillar horizontal walls
for lno=1:Npillars
    fprintf(fileID,strcat('Transfinite Curve {',num2str(Npillars*4+8+(lno-1)*5),' , ',num2str(Npillars*4+8+1+(lno-1)*5),'}', ' = ', num2str(numEleHorzP),...
            ' Using Progression 1;\n'));
    fprintf(fileID,'//+\n');
end

% in between walls

for lno=2:Npillars-1
    fprintf(fileID,strcat('Transfinite Curve {',num2str(Npillars*4+5+(lno-1)*5),' , ',num2str(Npillars*4+6+(lno-1)*5),' , ',num2str(Npillars*4+7+(lno-1)*5),'}',...
            ' = ', num2str(numEleibwnP),' Using Bump\t',num2str(StrRatIbwn),';\n'));
    fprintf(fileID,'//+\n'); 
end

fprintf(fileID,strcat('Transfinite Curve {',num2str(Npillars*4+5), ', ', num2str(Npillars*4+6), ', ',num2str(Npillars*4+7),'}',...
            ' = ', num2str(numEleSEP),' Using Bump\t',num2str(StrRatIbwn),';\n'));
fprintf(fileID,'//+\n'); 

fprintf(fileID,strcat('Transfinite Curve {',num2str(Npillars*4+5+Npillars*5), ', ', num2str(Npillars*4+6+Npillars*5), ', ',num2str(Npillars*4+7+Npillars*5),'}',...
            ' = ', num2str(numEleSEP),' Using Bump\t',num2str(StrRatIbwn),';\n'));
fprintf(fileID,'//+\n'); 

for lno=1:Npillars
    fprintf(fileID,strcat('Transfinite Curve {',num2str(4+(lno-1)*4),' , ',num2str(6+(lno-1)*4),'}',...
            ' = ',num2str(numEleVert),' Using Bump\t',num2str(StrRat),';\n'));
    fprintf(fileID,'//+\n'); 
end

fprintf(fileID,strcat('Transfinite Curve {2,',num2str(3+Npillars*4+1),'}',...
            ' = ',num2str(numEleVert),' Using Bump\t',num2str(StrRat),';\n'));
fprintf(fileID,'//+\n');

for Sno=1:totalNoSurf
    fprintf(fileID,strcat('Transfinite Surface {',num2str(Sno),'};\n'));
    fprintf(fileID,'//+\n');
end


fprintf(fileID,"Mesh 1;\n");
fprintf(fileID,"Mesh 2;\n");
fprintf(fileID,"SetOrder 2;\n");
fprintf(fileID,"RenumberMeshElements;\n");
fprintf(fileID,"Mesh.Format = 1;\nMesh.MshFileVersion = 2.2;\nMesh.SaveAll = 0;\nMesh.Binary = 0;//+");
fclose(fileID);


