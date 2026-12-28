# Pair SEND and ACK_RECV at n0 for n0-n3. Unique message IDs are model IDs,
# not raw on-wire TCP sequence numbers. Exclude duplicates/ambiguous pairs.
BEGIN {FS=","; OFS=","; print "message_id,send_time_s,rtt_ms"}
NR == 1 {next}
$3=="n0" && $4=="n0-n3" {
    id=$5
    if ($1=="SEND") {
        if (!(id in sent)) { order[++n]=id; sent[id]=$2+0 }
        else duplicate[id]=1
    }
    if ($1=="ACK_RECV") {
        if (!(id in received)) received[id]=$2+0
        else duplicate[id]=1
    }
}
END {
    for (i=1;i<=n;i++) {
        id=order[i]
        if (!(id in received) || duplicate[id] || received[id]<sent[id]) {
            skipped++
            continue
        }
        printf "%s,%.9f,%.6f\n", id, sent[id], 1000*(received[id]-sent[id])
        matched++
    }
    if (matched == 0) {print "No valid pairs" > "/dev/stderr"; exit 1}
    printf "Matched %d; skipped %d ambiguous/unmatched sends\n", matched, skipped > "/dev/stderr"
}
