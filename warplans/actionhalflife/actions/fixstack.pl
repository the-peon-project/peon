#!/usr/bin/perl
# Clear the executable-stack (PF_X) flag from a 32-bit ELF's PT_GNU_STACK
# program header. Old GoldSrc game DLLs (e.g. AHL's ahl_i386.so, 2005) are
# linked with an RWE GNU_STACK; modern host kernels refuse to enable an
# executable stack ("cannot enable executable stack ... Invalid argument").
# Clearing PF_X (RWE -> RW) is the standard execstack -c operation.
use strict; use warnings;
my $f = $ARGV[0] or die "usage: fixstack.pl <elf>\n";
open(my $fh, "+<", $f) or die "open $f: $!";
local $/; my $data = <$fh>;
close($fh);
die "not an ELF file\n" unless substr($data, 0, 4) eq "\x7fELF";
die "not 32-bit (EI_CLASS=" . ord(substr($data,4,1)) . ")\n" unless ord(substr($data,4,1)) == 1;
my $e_phoff  = unpack("V", substr($data, 28, 4));
my $e_phents = unpack("v", substr($data, 42, 2));
my $e_phnum  = unpack("v", substr($data, 44, 2));
my ($PT_GNU_STACK, $PF_X) = (0x6474E551, 1);
my $found = 0;
for my $i (0 .. $e_phnum - 1) {
    my $off = $e_phoff + $i * $e_phents;
    next unless unpack("V", substr($data, $off, 4)) == $PT_GNU_STACK;
    $found = 1;
    my $pfo   = $off + 24;               # p_flags offset within Elf32_Phdr
    my $flags = unpack("V", substr($data, $pfo, 4));
    if ($flags & $PF_X) {
        substr($data, $pfo, 4) = pack("V", $flags & ~$PF_X);
        open(my $out, "+<", $f) or die "reopen $f: $!";
        seek($out, 0, 0); print $out $data; close($out);
        print "patched GNU_STACK flags $flags -> ", ($flags & ~$PF_X), " (offset $pfo)\n";
    } else {
        print "GNU_STACK already non-exec (flags $flags)\n";
    }
    last;
}
die "PT_GNU_STACK program header not found\n" unless $found;
