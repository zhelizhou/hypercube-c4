// Upper envelope for Q5s with at least one Q4 outside a prescribed palette.
#include "facet_matching_keys.hpp"
#include <limits>
#include <numeric>
#include <string>
using Price=int64_t;

template<class T> vector<T> read_all(const char* path){
    ifstream f(path,ios::binary|ios::ate);assert(f);
    const auto n=f.tellg();assert(n>=0 && n%sizeof(T)==0);
    vector<T> v(n/sizeof(T));f.seekg(0);
    if(n)f.read(reinterpret_cast<char*>(v.data()),n);
    assert(f);return v;
}
int main(int argc,char**argv){
    assert(argc==5);initialize();
    const auto masks=read_all<U>(argv[1]);
    const auto prices=read_all<Price>(argv[2]);
    const auto choices=read_all<int32_t>(argv[3]);
    const unsigned budget=stoul(argv[4]);assert(budget>0);
    assert(masks.size()==3212821&&prices.size()==masks.size());
    const size_t n=masks.size();vector<bool> inside(n);
    for(int j:choices){assert(j>=0&&size_t(j)<n&&!inside[j]);inside[j]=true;}
    vector<int> anchors;
    for(int i=0;i<int(n);++i)if(!inside[i])anchors.push_back(i);
    assert(anchors.size()>budget);
    const Price peak=*max_element(prices.begin(),prices.end());
    const Price bottom=*min_element(prices.begin(),prices.end());
    assert(bottom>numeric_limits<Price>::min()/16&&peak<numeric_limits<Price>::max()/16);
    partial_sort(anchors.begin(),anchors.begin()+budget+1,anchors.end(),[&](int i,int j){
        return prices[i]>prices[j]||(prices[i]==prices[j]&&i<j);
    });
    // Any outside anchor below the selected ones costs at most cutoff.
    const Price cutoff=prices[anchors[budget]];
    vector<Price> best(1<<20,cutoff);
    for(size_t i=0;i<n;++i)if(prices[i]>cutoff){
        for(const auto& f:facets){
            int k=canonical[256*readbits(masks[i],f.edge)+readbits(masks[i],f.link)];
            best[k]=max(best[k],prices[i]);
        }
    }
    for(int k=0;k<int(best.size());++k)best[k]=best[canonical[k]];
    Price certified=9*peak+cutoff;
    const Price original=9*peak+prices[anchors[0]];
    unsigned tested=0;
    for(size_t k=0;k<budget;++k){
        const int i=anchors[k];if(prices[i]+9*peak<=certified)break;
        array<const Price*,8> row;
        for(int j=0;j<8;++j)row[j]=&best[256*readbits(masks[i],facets[j].edge)];
        ++tested;
        for(const auto& s:side){
            Price total=prices[i]+peak;
            for(int j=0;j<8;++j)total+=row[j][s[j]];
            certified=max(certified,total);
            if(certified==original)break;
        }
    }
    assert(certified<=original);
    cout<<"exterior sum "<<certified<<" original "<<original<<" cutoff "<<cutoff
        <<" peak "<<peak<<" explicit anchors "<<tested<<endl;
}
