// Full integer four-cube price search. The edge order is immaterial.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <vector>
using namespace std;
using Z=int64_t;
using U=uint32_t;
int edges[16][16],u[32],v[32],cnt;
void add(int a,int b){edges[a][b]=edges[b][a]=cnt;u[cnt]=a;v[cnt++]=b;}
struct Gather {
 U parts[4][256]={};
 void make(const vector<int>& ids) {
  for(int k=0;k<4;k++) for(int a=0;a<256;a++){
   U w=U(a)<<(8*k);
   for(size_t j=0;j<ids.size();j++)parts[k][a]|=((w>>ids[j])&1)<<j;
  }
 }
 inline U at(U w) const {
  return parts[0][w&255]|parts[1][(w>>8)&255]|parts[2][(w>>16)&255]|parts[3][w>>24];
 }
};
Gather face[24],edge[32],corner[16];
Z f[1<<20],e[1024],c[65536];
bool ok(int m) {
 for(int x=0;x<8;x++)for(int i:{1,2,4})for(int j:{1,2,4})if(i<j&&!(x&(i|j))){
  if((m>>edges[x][x+i]&m>>edges[x][x+j]&m>>edges[x+i][x+i+j]&m>>edges[x+j][x+i+j])&1)return false;
 }
 return true;
}
int main(int argc,char**argv){
 assert(argc==2);
 FILE* fin=fopen(argv[1],"rb");assert(fin);
 for(auto [w,n]:{pair{f,1<<20},pair{e,1024},pair{c,65536}}){
  assert(fread(w,sizeof(Z),n,fin)==size_t(n));
  for(int i=0;i<n;i++)assert(w[i]>=-100000000000000000LL&&w[i]<=100000000000000000LL);
 }
 assert(fgetc(fin)==EOF);fclose(fin);
 for(int b:{0,8})for(int x=0;x<8;x++)for(int i:{1,2,4})if(!(x&i))add(x+b,x+b+i);
 for(int x=0;x<8;x++)add(x,x+8);
 int h=0;
 for(int x=0;x<16;x++){
  vector<int> vs;
  for(int i:{1,2,4,8})vs.push_back(edges[x][x^i]);
  for(int i:{1,2,4,8})for(int j:{1,2,4,8})if(i<j){
   vs.push_back(edges[x^i][x^i^j]);vs.push_back(edges[x^j][x^i^j]);
   if(x&(i|j))continue;
   vector<int> a;
   auto cycle=[&](int s){
    for(int z:{edges[s][s^i],edges[s][s^j],edges[s^i][s^i^j],edges[s^j][s^i^j]})a.push_back(z);
   };
   cycle(x);
   for(int k:{1,2,4,8})if(k!=i&&k!=j){
    for(int y:{x,x^i,x^j,x^i^j})a.push_back(edges[y][y^k]);
    cycle(x^k);
   }
   face[h++].make(a);
  }
  corner[x].make(vs);
 }
 assert(h==24&&cnt==32);
 for(int t=0;t<32;t++){
  int x=u[t],y=v[t];vector<int> a;
  for(int i:{1,2,4,8})if((x^y)!=i)for(int z:{edges[x][x^i],edges[y][y^i],edges[x^i][y^i]})a.push_back(z);
  a.push_back(t);edge[t].make(a);
 }
 // Two legal parallel Q3 layers modulo simultaneous translations,
 // permutations of the three axes, and exchange of layers.
 vector<int> q,iso;
 for(int m=0;m<4096;m++)if(ok(m))q.push_back(m);
 vector<array<int,4096>> acts;
 array<int,3> p{1,2,4};
 do{
  for(int b=0;b<8;b++){
   auto map=[&](int x){int y=b;for(int i=0;i<3;i++)if(x>>i&1)y^=p[i];return y;};
   array<int,4096> a{};
   for(int m:q)for(int d=0;d<12;d++)if(m>>d&1)a[m]|=1<<edges[map(u[d])][map(v[d])];
   acts.push_back(a);
  }
 }while(next_permutation(p.begin(),p.end()));
 vector<bool> seen(1<<24);
 int cross[256]={};
 for(int k=0;k<256;k++)for(int t=0;t<12;t++)if(k>>u[t]&k>>v[t]&1)cross[k]|=1<<t;
 int pairs=0,full=0;
 Z best=INT64_MIN;U witness=0;
 for(int a:q)for(int b:q){
  if(seen[a|(b<<12)])continue;
  ++pairs;
  for(auto &g:acts)seen[g[a]|(g[b]<<12)]=seen[g[b]|(g[a]<<12)]=true;
  for(int k=0;k<256;k++)if(!(a&b&cross[k])){
   ++full;
   U w=U(a)|(U(b)<<12)|(U(k)<<24);
   Z total=0;
   for(auto& i:face)total+=f[i.at(w)];
   for(auto& i:edge)total+=e[i.at(w)];
   for(auto& i:corner)total+=c[i.at(w)];
   if(total>best)best=total,witness=w;
  }
 }
 assert(pairs==90179&&full==13150453);
 printf("%d %d %lld %u\n",pairs,full,(long long)best,witness);
}
