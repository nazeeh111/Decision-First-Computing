// Evaluate a finite compatibility problem supplied by recount.py.
// An input describes the allowed pair labels and a small residue automaton.
// The memo table depends only on the unvisited alphabets. Each histogram
// counts accepted suffixes by the terminal automaton state reached when
// the pairs are processed from last to first.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <utility>
#include <vector>
using Mask=__uint128_t;
using Count=std::uint64_t;
using Remaining=std::array<Mask,8>;
struct Hash {
    std::size_t operator()(const Remaining& r) const {
        std::size_t h=0;
        for(Mask m:r) if(m){
            h ^= Count(m)+(Count(m>>64)*0xd94a524292b1265bULL)+(h<<6)+(h>>2);
        }
        return h;
    }
};
using Histogram=std::vector<std::pair<unsigned,Count>>;
static std::array<std::unordered_map<Remaining,Histogram,Hash>,8> memo;
static int n,k;
static unsigned step[80][196];
static Mask compatibility[8][8][80];
static const Histogram terminal={{0,1}};

static const Histogram& solve(const Remaining& r,int i) {
    if(i==n)return terminal;
    auto& cache=memo[i];
    auto old=cache.find(r);
    if(old!=cache.end())return old->second;
    std::array<Count,196> acc{};
    for(Mask m=r[i];m;m &= m-1){
        int label=Count(m)?__builtin_ctzll(Count(m)):64+__builtin_ctzll(Count(m>>64));
        Remaining next{};
        for(int j=i+1;j<n;j++)next[j]=r[j]&compatibility[i][j][label];
        for(const auto& [state,total]:solve(next,i+1))acc[step[label][state]]+=total;
    }
    auto& result=cache[r];
    for(unsigned j=0;j<acc.size();j++) if(acc[j])result.emplace_back(j,acc[j]);
    return result;
}

int main() {
    std::cin>>n>>k;
    if(!std::cin || n<1 || n>8 || k<1 || k>80)return 2;
    // At most 80^8 words, safely within uint64_t.
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)for(int label=0;label<k;label++){
        Count hi,lo;
        if(!(std::cin>>hi>>lo))return 3;
        auto m=(Mask(hi)<<64)|lo;
        if(m>>k)return 4;
        compatibility[i][j][label]=m;
    }
    for(int state=0;state<196;state++)for(int label=0;label<k;label++){
        auto& entry=step[label][state];
        if(!(std::cin>>entry)||entry>=196)return 5;
    }
    Remaining all{};
    std::fill_n(all.begin(),n,(Mask(1)<<k)-1);
    for(auto [index,number]:solve(all,0))std::cout<<index<<" "<<number<<"\n";
    std::cerr<<"Distinct lists of allowed labels by depth";
    for(int i=0;i<n;i++)std::cerr<<" "<<memo[i].size();
    std::cerr<<"\n";
}
