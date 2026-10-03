# Independent replicator (2026-10-03), Ruby, different algorithm: combinatorial decomposition.
# N(m) = # binary strings of length m with no run of k zeros (k-bonacci-type count, computed by its own DP on m).
# I_n(i)*2^(n-1) = N(i-1)N(n-i) - sum_{a+b<=k-2} L(a)*R(b), where L(a) = # working left blocks of length i-1
# ending in exactly a failures (a<k).
require 'json'
def nfun(k, m_max)
  n = Array.new(m_max+2, 0)
  (0..m_max).each { |m| n[m] = m < k ? 2**m : (1..k).sum { |s| n[m-s] } }  # last zero-run then a 1 ... recurrence N(m)=sum_{s=1..k} N(m-s)
  n
end
def ends_exact(nn, len, a)        # working strings of length len with exactly a trailing zeros
  return 0 if a > len
  return 1 if a == len
  nn[len-a-1]
end
def bi(n, k, i, nn)
  w1 = nn[i-1]*nn[n-i]
  w0 = 0
  (0..k-2).each { |a| (0..k-2-a).each { |b| w0 += ends_exact(nn, i-1, a)*ends_exact(nn, n-i, b) } }
  w1 - w0
end
# sanity: N(m) recurrence base check for m>=k: N(m) = sum_{s=1..k} N(m-s) (strings = prefix ending in 1 after s-1 zeros...)
dir = ARGV[0]
checked = 0; ok = 0
['first_counterexamples.json','first_counterexamples_ceil.json'].each do |f|
  JSON.parse(File.read(File.join(dir,f))).each do |r|
    k,n,i,j,t = r.values_at('k','n','i','j','t')
    nn = nfun(k, n+2)
    a = bi(n,k,i,nn); b = bi(n,k,j,nn)
    good = (j == t*k+1) && t >= 2 && i > j && a < b && 2 < k && 2*k < n
    checked += 1; ok += 1 if good
    puts "#{f} k=#{k} n=#{n} i=#{i} j=#{j} t=#{t} 2^(n-1)(I(j)-I(i))=#{b-a} #{good ? 'OK':'FAIL'}" if k <= 4 || !good
  end
end
puts "records checked=#{checked} ok=#{ok}"
