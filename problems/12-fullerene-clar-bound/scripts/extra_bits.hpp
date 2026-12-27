// For n=130 use 128 low bits and two bits in an extra word.
using Low = unsigned __int128;
struct Mask {
    Low lo;
    unsigned hi;
    constexpr Mask(Low a=0, unsigned b=0): lo(a),hi(b) {}
    explicit operator bool() const { return lo || hi; }
    bool operator==(Mask b) const { return lo==b.lo && hi==b.hi; }
    Mask operator&(Mask b) const { return {lo&b.lo,hi&b.hi}; }
    Mask operator|(Mask b) const { return {lo|b.lo,hi|b.hi}; }
    Mask operator^(Mask b) const { return {lo^b.lo,hi^b.hi}; }
    Mask operator-(unsigned one) const {
        assert(one==1);
        return {lo-1,hi-(lo==0)};
    }
    Mask& operator&=(Mask b) {return *this=*this&b;}
    Mask& operator|=(Mask b) {return *this=*this|b;}
    Mask& operator^=(Mask b) {return *this=*this^b;}
};
static Mask bit(int i) {
    assert(0<=i && i<=130);
    return i<128 ? Mask(Low(1)<<i) : Mask(0,1u<<(i-128));
}
static int first(Mask m) {
    assert(m);
    if(!m.lo) return 128+__builtin_ctz(m.hi);
    return uint64_t(m.lo) ? __builtin_ctzll(uint64_t(m.lo)) : 64 + __builtin_ctzll(uint64_t(m.lo>>64));
}
