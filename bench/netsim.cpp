// Zero-delay, steady-value simulator for a topologically sorted network.
// Evaluate once immediately before each edge. No cell-internal or glitch model.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
struct Gate {
    uint64_t table;
    int out;
    int pins[6];
};
struct Flop { int q,qn,d,en,r,s; };
struct Load { int sinks; double ff; };
int main(int argc,char **argv){
    if(argc!=3) return 2;
    ifstream desc(argv[1]), stim(argv[2]);
    int N,ng,nf,nword,na,ni,rst,valid,ready,done,clk;
    if(!(desc>>N>>ng>>nf>>nword>>na>>ni>>rst>>valid>>ready>>done>>clk)) return 3;
    if(nword>64 || nword<1) return 4;
    vector<int> word(nword),addr(na),idx(ni);
    for(auto &x:word)desc>>x;
    for(auto &x:addr)desc>>x;
    for(auto &x:idx)desc>>x;
    vector<Gate> gates(ng);
    vector<Flop> regs(nf);
    vector<Load> loads(N);
    for(auto &g:gates){ desc>>g.table>>g.out; for(auto &pin:g.pins)desc>>pin; }
    for(auto &f:regs) desc>>f.q>>f.qn>>f.d>>f.en>>f.r>>f.s;
    for(auto &l:loads) desc>>l.sinks>>l.ff;
    if(!desc || !stim || loads[clk].sinks!=nf) return 5;
    vector<uint8_t> v(N,0), prev(N,0),next(nf);
    vector<unsigned> flips(N,0);
    v[1]=1;
    for(auto f:regs)if(f.qn>=0)v[f.qn]=1;
    auto bus=[&](const vector<int>&p){
        int r=0;
        for(int i=0;i<(int)p.size();i++)r|=v[p[i]]<<i;
        return r;
    };
    int group=-1,cycles=0,reads=0,answers=0,line=0,groupcount=0;
    auto flush=[&](){
        if(group<0)return;
        uint64_t toggles=0,events=0;
        double load=0;
        for(int i=2;i<N;i++)if(i!=clk && loads[i].sinks){
            toggles+=flips[i];
            events+=uint64_t(flips[i])*loads[i].sinks;
            load+=flips[i]*loads[i].ff;
        }
        cout.precision(15);
        cout<<group<<" "<<cycles<<" "<<reads<<" "<<toggles<<" "<<events<<" "<<2LL*cycles*nf
            <<" "<<load<<" "<<2.*cycles*loads[clk].ff<<"\n";
        cycles=reads=0;
        fill(flips.begin(),flips.end(),0);
        groupcount++;
    };
    int g,r,va,er,ea,ed,ew;
    uint64_t data;
    int prev_done=0,prev_winner=0;
    while(stim>>g>>r>>va>>hex>>data>>dec>>er>>ea>>ed>>ew){
        ++line;
        if(g!=group){ flush(); group=g; }
        v[valid]=va; v[rst]=r;
        for(int i=0;i<nword;i++)v[word[i]]=(data>>i)&1;
        for(const auto &u:gates){
            const auto p=u.pins;
            unsigned a=v[p[0]]|(v[p[1]]<<1)|(v[p[2]]<<2)|(v[p[3]]<<3)|(v[p[4]]<<4)|(v[p[5]]<<5);
            v[u.out]=(u.table>>a)&1;
        }
        if(v[ready]!=er || (er && bus(addr)!=ea) ||
           (line>1 && (v[done]!=prev_done || (prev_done && bus(idx)!=prev_winner)))){
            cerr<<"Mismatch line "<<line<<" ready "<<int(v[ready])<<"/"<<er<<" addr "<<bus(addr)
                <<"/"<<ea<<" done "<<int(v[done])<<"/"<<prev_done<<" winner "<<bus(idx)<<"/"<<prev_winner<<endl;
            return 6;
        }
        prev_done=ed; prev_winner=ew; answers+=ed;
        if(g>=0){
            ++cycles; reads+=va*er;
            for(int i=2;i<N;i++)flips[i]+=v[i]^prev[i];
        }
        copy(v.begin(),v.end(),prev.begin());
        for(int i=0;i<nf;i++){
            auto f=regs[i];
            next[i]=v[f.en]?(v[f.r]?0:(v[f.s]?1:v[f.d])):v[f.q];
        }
        for(int i=0;i<nf;i++){
            auto f=regs[i];
            v[f.q]=next[i];
            if(f.qn>=0)v[f.qn]=1-next[i];
        }
    }
    if(!stim.eof() || !groupcount || !answers || prev_done) return 7;
    flush();
    cout<<"PASS "<<line<<" "<<answers<<endl;
}
