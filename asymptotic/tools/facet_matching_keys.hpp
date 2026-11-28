// Q4 facet labels and the common vertical matching in a Q5.
#pragma once
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>
using namespace std;
using U=uint32_t;
int drop(int x,int j){return (x% (1<<j))|((x>>(j+1))<<j);}
int insertbit(int x,int j,int t){return (x% (1<<j))|((x>>j)<<(j+1))|(t<<j);}
int slot(int x,int d){if(!d)return x>>1;return ((x&1)?8:20)+4*(d-1)+drop(x>>1,d-1);}
struct Face {array<int,12> edge{};array<int,8> link{},pos{};};
array<Face,8> facets;
struct Act {array<int,4096> edges{};array<int,256> vertices{};};
vector<Act> acts;
array<int,1<<20> canonical;
array<array<unsigned char,8>,65536> side;
int readbits(U x,const auto& positions){
    int y=0;for(int j=0;j<int(positions.size());++j)y|=((x>>positions[j])&1)<<j;return y;
}
void initialize(){
    for(int d=0;d<4;++d)for(int t=0;t<2;++t){
        auto& f=facets[2*d+t];
        for(int u=0;u<8;++u){
            int x=insertbit(u,d,t);f.pos[u]=x;f.link[u]=slot(x,d);
            for(int j=0;j<3;++j)if(!(u&(1<<j)))f.edge[4*j+drop(u,j)]=slot(x,j+(j>=d));
        }
    }
    array<int,3> p{0,1,2};
    do{for(int shift=0;shift<8;++shift){
        auto& a=acts.emplace_back();int ep[12],vp[8];
        for(int u=0;u<8;++u){
            int v=shift;for(int j=0;j<3;++j)if(u&(1<<j))v^=1<<p[j];
            vp[u]=v;
            for(int j=0;j<3;++j)if(!(u&(1<<j)))ep[4*j+drop(u,j)]=4*p[j]+drop(v,p[j]);
        }
        for(unsigned x=1;x<4096;++x)a.edges[x]=a.edges[x&(x-1)]|(1<<ep[countr_zero(x)]);
        for(unsigned x=1;x<256;++x)a.vertices[x]=a.vertices[x&(x-1)]|(1<<vp[countr_zero(x)]);
    }}while(next_permutation(p.begin(),p.end()));
    for(int a=0;a<4096;++a)for(int b=0;b<256;++b){
        int& r=canonical[256*a+b];r=256*a+b;
        for(const auto& g:acts)r=min(r,256*g.edges[a]+g.vertices[b]);
    }
    for(int v=0;v<65536;++v)for(int f=0;f<8;++f)side[v][f]=readbits(v,facets[f].pos);
}
