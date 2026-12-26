// Count normalized ordered winner signatures, without listing all signatures.
// Pair i consists of radio rows i and i+8. State stores intervals for the
// unassigned rows and a few properties needed for necessary/sufficient tests.
// A dead label (-1) consumes no interval. See STATES.md for the inequalities.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
using namespace std;
using U=uint64_t;
constexpr int N=8;
int h[2*N][2*N];
struct Key {
    U lo,hi;
    int a,b,par,whole,z;
    bool operator==(const Key& k) const {
        return lo==k.lo && hi==k.hi && a==k.a && b==k.b &&
               par==k.par && whole==k.whole && z==k.z;
    }
};
struct Hash {
    size_t operator()(const Key& k) const {
        U info=((k.a*5+k.b)*3+k.par)*34+k.whole*17+k.z;
        return ((k.lo*0x9e3779b97f4a7c15ULL)^(k.hi*0xc2b2ae3d27d4eb4fULL))+
            info*0x517cc1b727220a95ULL;
    }
};
int get(U x,int i) {return int((x>>(4*i))&15ULL);}
void put(U& x,int i,int v) {x=(x&~(15ULL<<(4*i)))|(U(v)<<(4*i));}
void take(Key& k, int i,int u,int t) {
    put(k.lo,i,0); put(k.hi,i,0);
    if(u<0) return;
    for(int a=t+1;a<N;a++) for(int j:{a,a+N}){
        int d=h[i][j]-1;
        if(u-d>get(k.lo,j)) put(k.lo,j,u-d);
        if(u+d<get(k.hi,j)) put(k.hi,j,u+d);
    }
}
int residue(int r,int n) {return n<0 || r==4 ? 4 : (r+n)%4;}
int main(int argc,char **argv){
    const int cap=argc>1 ? stoi(argv[1]) : 9;
    for(auto &r:h) for(int &v:r) if(!(cin>>v)) return 2;
    for(int delta:{0,1}) {
        unordered_map<Key,U,Hash> now,next;
        now[{0,0x1111111111111111ULL*cap,0,0,0,0,0}]=1;
        for(int i=0;i<N;i++) {
            next.clear();
            for(const auto& [k,ways]:now) {
                for(int x=-1;x<=get(k.hi,i);x++) {
                    if((i==0 && x!=0) || (x>=0 && x<get(k.lo,i))) continue;
                    for(int y=-1;y<=get(k.hi,i+N);y++) {
                        if(y>=0 && y<get(k.lo,i+N)) continue;
                        bool both=x>=0 && y>=0;
                        if(both && (abs(x-y)>=h[i][i+N] || abs(x-y)%2!=delta)) continue;
                        Key v=k;
                        take(v,i,x,i); take(v,i+N,y,i);
                        v.a=residue(k.a,x); v.b=residue(k.b,y);
                        if(x<0 && y<0) v.par=2;
                        else if(k.par!=2) v.par^=(x>=0 ? x : y+delta)&1;
                        v.whole|=int(both);
                        v.z+=(x==0)+(y==0);
                        next[v]+=ways;
                    }
                }
            }
            now.swap(next);
            cerr<<delta<<" "<<i+1<<" "<<now.size()<<endl;
        }
        // Counts with g0=0 split by the multiplicity z of the zero.
        // A complete half needs sum divisible by four. With no empty
        // pair, parity of the eventual sum in each half is fixed.
        U lower[17]={},upper[17]={};
        for(const auto& [k,ways]:now) {
            if(k.par==1 || k.a%4 || k.b%4) continue;
            upper[k.z]+=ways;
            if(k.a==4 && k.b==4 && k.whole) lower[k.z]+=ways;
        }
        for(int i=1;i<=16;i++) cout<<delta<<" "<<i<<" "<<lower[i]<<" "<<upper[i]<<"\n";
    }
}
