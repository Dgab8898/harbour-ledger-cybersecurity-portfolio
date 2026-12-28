BEGIN {FS=","}
NR==1 {next}
{
    x=$3+0
    if (!n || x<min) min=x
    if (!n || x>max) max=x
    n++; total+=x
}
END {
    if (!n) exit 1
    printf "samples,min_ms,mean_ms,max_ms\n%d,%.6f,%.6f,%.6f\n",n,min,total/n,max
}
