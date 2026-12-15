# decode stubby CLKSTOPC/CLKSTOPS values against mb86s27-clk.h names
# names: (bank, bit) -> symbol
B = {0:'A',1:'B',2:'C',3:'D',4:'E',5:'F'}
names = {
 (0,1):'bPDBSTP',(0,3):'bHAPSTP',(0,4):'bDSPCK',(0,5):'bDSPAX',(0,10):'bSENCK',(0,11):'bSENAP',
 (0,14):'bGPIOAP',(0,18):'bCECCLK',(0,19):'bRCK',(0,20):'bAU0CK',(0,21):'bAU1CK',(0,22):'bAU2CK',
 (0,23):'bNETAUCK',(0,26):'bPERIAP',(0,27):'bPERIAH',
 (1,0):'bHDMEAH',(1,1):'bXDMEAX',(1,4):'bNFCK',(1,7):'bNFAX',(1,8):'bSD0CK',(1,9):'bSD0AH',
 (1,12):'bSD1U1CK',(1,13):'bSD1U2CK',(1,15):'bSD1AX',(1,18):'bRELCAH',(1,21):'bPCIE0AX',
 (1,23):'bPCIE1AX',(1,24):'bOSCCK',(1,26):'bNETSAX',
 (2,0):'bIIPCK',(2,1):'bIIPAP',(2,2):'bIIPAH',(2,3):'bIIPAX',(2,4):'bB2YCK',(2,5):'bB2YAP',
 (2,6):'bB2YAH',(2,7):'bB2YAX',(2,9):'bLCDCK',(2,10):'bHIFCK',(2,13):'bDISPAP',(2,14):'bDISPAH',
 (2,15):'bDISPAX',(2,16):'bWDRCK',(2,20):'bJPGCK',(2,22):'bJPGAH',(2,23):'bJPGAX',
 (2,28):'bRIBCK',(2,29):'bRIBAH',(2,31):'bRIBAX',
 (3,1):'bXCHAP',(3,3):'bXCHAX',(3,8):'bAHFDCK',(3,9):'bAHIPCK',(3,10):'bAHIPAH',(3,11):'bAHIPAX',
 (3,16):'bJHDRCK',(3,18):'bJHDRAH',(3,19):'bJHDRAX',(3,20):'bSROCK',(3,21):'bAPCK',(3,23):'bSNCK',
 (3,24):'bPROCK',(3,25):'bPROAP',(3,26):'bPROAH',(3,27):'bPROAX',(3,28):'bSPRCK',(3,29):'bSPRAP',
 (3,31):'bSPRAX',
 (4,4):'bMICAX',(4,5):'bMICAP',(4,6):'bMICAH',(4,10):'bSRAMAX',(4,16):'bIMGAP',(4,17):'bIDECAH',
 (4,18):'bITOPAX',(4,20):'bSDI0AX',(4,21):'bSDI0AP',(4,24):'bSDI1AX',(4,25):'bSDI1AP',
 (4,28):'bSDI2AX',(4,29):'bSDI2AP',
 (5,0):'bELA0CK',(5,1):'bELA0AP',(5,3):'bELA0AX',(5,4):'bELA1CK',(5,5):'bELA1AP',(5,7):'bELA1AX',
 (5,8):'bDPPCK',(5,10):'bDPPAH',(5,11):'bDPPAX',(5,12):'bSRRCK',(5,14):'bSRRAH',(5,15):'bSRRAX',
}

def dec(bank, val):
    out=[]
    for bit in range(32):
        if val >> bit & 1:
            out.append(names.get((bank,bit), 'bit%d' % bit))
    return out

vals = [
 ('CLKSTOPC_A (RUN)', 0, 0x0C8C4C0A),
 ('CLKSTOPS_A (STOP)', 0, 0x00700C30),
 ('CLKSTOPC_B (RUN)', 1, 0x05000393),
 ('CLKSTOPS_B (STOP)', 1, 0x00A4B000),
 ('CLKSTOPS_C (STOP)', 2, 0xB0D1E6FF),
 ('CLKSTOPS_D (STOP)', 3, 0xBFBD0F0A),
 ('CLKSTOPC_E (RUN)', 4, 0x33370470),
 ('CLKSTOPS_F (STOP)', 5, 0x0000DDBA),
 ('CLKSTOPC_F (RUN)', 5, 0x00000001),
]
for tag, bank, v in vals:
    print('%s = 0x%08X  bank %s:' % (tag, v, B[bank]))
    print('   RUN bits:', ', '.join(dec(bank, v)))
    print()
