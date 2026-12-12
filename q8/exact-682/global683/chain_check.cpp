// Independent integer check of the link costs, including arrivals from clean shared sides.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdio>
#include <cstdint>
#include <numeric>
using namespace std;
using V=array<int,4>;
int T[9][8][8];
int pay(int r,int a,int b,int x,int y,int p,int q){
 if(r!=4)return T[r][a][b];
 if(a>b)return pay(r,b,a,y,x,q,p);
 if(a==1&&b==2)return y!=3?9:(q%2?6:12);
 if(a==2&&b==2){
  if((x==3&&p%2)||(y==3&&q%2))return 6;
  return 6-3*(x==3)-3*(y==3);
 }
 return T[4][a][b];
}
int vertex(int r,int E){
 int t[8]={};int k=0;
 for(int j=1;j<r;++j)for(int i=0;i<j;++i)if((E>>k++)&1)++t[i],++t[j];
 int highest=0;
 for(int f=0; f<(r==4?81:1); ++f){
  int cost=0; k=0;
  int a[8]={},h=f;
  for(int i=0;i<r;i++)a[i]=h%3,h/=3;
  for(int j=1;j<r;++j)for(int i=0;i<j;++i)if((E>>k++)&1)
    cost+=pay(r,t[i],t[j],a[i]?3:4,a[j]?3:4,a[i],a[j]);
  highest=max(highest,cost);
 }
 return highest;
}
long long cnt=0,patterns=0;
void test(V r,V t,V b){
 int n=0,p=0,tot=0;
 for(int i=0;i<4;++i){
  int j=(i+1)%4,k=(i+3)%4;
  n+=(r[i]==3&&r[j]==3&&t[i]==2&&t[j]==1&&t[k]==1&&b[i]%2);
  p+=35*pay(r[i],t[k],t[i],r[k],r[j],b[k],b[i])+420*b[i]/t[i];
  tot+=b[i];
 }
 int need=14-accumulate(r.begin(),r.end(),0)+accumulate(t.begin(),t.end(),0)-3-*min_element(t.begin(),t.end());
 if(tot<need)return;
 cnt++;
 if(p<840+210*n){
  printf("fail %d %d ",p,n); for(auto a:{r,t,b}){for(int x:a)printf("%d",x);printf(" ");}puts("");fflush(stdout);assert(false);
 }
}
void labels(V r,V t,int i=0){
 if(i<4){
  for(int h=1;h<min(r[i],r[(i+1)%4]);++h){t[i]=h;labels(r,t,i+1);}return;
 }
 patterns++;
 // Fix the parities. Any further increment of 2 increases the price.
 int need=14-accumulate(r.begin(),r.end(),0)+accumulate(t.begin(),t.end(),0)-3-*min_element(t.begin(),t.end());
 for(int mask=0; mask<16;mask++){
  V b{};int left=need;
  for(int j=0;j<4;++j)b[j]=mask>>j&1,left-=b[j];
  // use all required increments on the cheapest side. No upper bounds needed.
  if(left>0)b[max_element(t.begin(),t.end())-t.begin()]+=2*((left+1)/2);
  test(r,t,b);
 }
}
int main(){
 for(int r=4;r<=8;r++)for(int i=1;i<r;i++)for(int j=i;j<r;j++){
  int a;assert(scanf("%d",&a)==1&&0<=a&&a<=24);
  T[r][i][j]=T[r][j][i]=a;
 }
 // Reduce r=8 by enumerating every labelled graph on 7 vertices, sorting
 // the first 7 degrees and testing all possible stars at vertex 8.
 for(int r=4;r<=8;r++){
  int high=0;long long n=0;
  for(int k=0;k<(1<<((r-1)*(r-2)/2));k++){
   int d[8]={};int s=0;
   for(int j=1;j<r-1;j++)for(int i=0;i<j;i++)if(k>>s++&1)++d[i],++d[j];
   if(!is_sorted(d,d+r-1))continue;
   for(int h=0;h<(1<<(r-1));h++){
    high=max(high,vertex(r,k|(h<<s)));n++;
   }
  }
  printf("r=%d graphs=%lld high=%d/24\n",r,n,high);
  assert(high<=12*(r-2)*(r-3));
 }
 for(int i=0;i<2401;i++){
  V r;int k=i;for(int &j:r)j=2+k%7,k/=7;
  if(*max_element(r.begin(),r.end())>=4)labels(r,V{});
 }
 printf("mixed faces %lld checks %lld\n",patterns,cnt);
 return 0;
}
