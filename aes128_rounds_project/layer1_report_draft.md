# Layer 1 Draft: Mathematical Analysis of AES-128

Name A: ____________________  
Name B: ____________________  
Course: Cryptography Project  
Algorithm: AES-128  
Paired Algorithm for Comparison: DES / 3DES  
Date: ____________________

## 1. Introduction

The Advanced Encryption Standard (AES) is a symmetric-key block cipher standardized by the U.S. National Institute of Standards and Technology (NIST) in FIPS 197. AES was selected from the Rijndael cipher family designed by Joan Daemen and Vincent Rijmen and became effective as a federal standard on May 26, 2002 [1]. In AES-128, the plaintext block size is 128 bits and the key size is 128 bits. The algorithm transforms the plaintext through ten rounds of substitution, permutation, linear mixing, and key addition.

AES was created to replace the Data Encryption Standard (DES), which had become too weak because its 56-bit key could be brute-forced with modern hardware. AES solved this problem by providing larger key sizes, a 128-bit block size, and a design that is efficient in both software and hardware [1], [2]. Today AES is one of the most widely deployed block ciphers in the world and is used in protocols and systems for file protection, network security, and secure storage.

This report explains the mathematical structure of AES-128, its key schedule, its encryption and decryption procedures, and its security basis. A comparison with DES and 3DES is also included because they are the paired algorithms for this project.

## 2. History and Motivation

DES was standardized in 1977 and was widely used for decades, but its 56-bit key became too short for long-term security. Public brute-force demonstrations in the late 1990s showed that DES keys could be recovered in practical time. Because of this, NIST initiated the AES competition to select a new symmetric encryption standard [2], [3].

Rijndael was proposed by Joan Daemen and Vincent Rijmen in 1998 and was selected by NIST in 2000 after an open evaluation process. AES was published as FIPS 197 on November 26, 2001, and became effective on May 26, 2002 [1]. AES was designed to provide:

- strong resistance against known cryptanalytic attacks
- support for larger key sizes
- efficient implementation in both hardware and software
- a clean mathematical structure that could be publicly analyzed

Unlike DES, which is a Feistel cipher with a 64-bit block and a short key, AES is a substitution-permutation network with a 128-bit block and key sizes of 128, 192, or 256 bits [1]. This larger design space makes exhaustive search far less practical and improves security margins for modern applications.

## 3. Mathematical Foundations

AES-128 is a substitution-permutation network. It operates on a 128-bit block arranged as a 4 x 4 byte matrix called the **state**:

\[
\text{State} =
\begin{bmatrix}
s_{0,0} & s_{0,1} & s_{0,2} & s_{0,3} \\
s_{1,0} & s_{1,1} & s_{1,2} & s_{1,3} \\
s_{2,0} & s_{2,1} & s_{2,2} & s_{2,3} \\
s_{3,0} & s_{3,1} & s_{3,2} & s_{3,3}
\end{bmatrix}
\]

AES uses four main round transformations:

### 3.1 SubBytes

`SubBytes` replaces every byte in the state using a nonlinear substitution table called the S-box. The AES S-box is not arbitrary. It is constructed in two stages [1]:

1. Take the multiplicative inverse of the byte in the finite field \( GF(2^8) \), with 0 mapped to 0.
2. Apply an affine transformation over \( GF(2) \).

This gives AES its main source of nonlinearity and helps protect against linear and differential cryptanalysis.

### 3.2 ShiftRows

`ShiftRows` cyclically shifts each row of the state to the left:

- row 0: no shift
- row 1: shift left by 1 byte
- row 2: shift left by 2 bytes
- row 3: shift left by 3 bytes

This spreads the influence of each byte across columns in later rounds.

### 3.3 MixColumns

`MixColumns` treats each column as a polynomial over \( GF(2^8) \) and multiplies it by a fixed matrix:

\[
\begin{bmatrix}
02 & 03 & 01 & 01 \\
01 & 02 & 03 & 01 \\
01 & 01 & 02 & 03 \\
03 & 01 & 01 & 02
\end{bmatrix}
\]

If a column is \( [a_0, a_1, a_2, a_3]^T \), then the first output byte is:

\[
b_0 = (02 \cdot a_0) \oplus (03 \cdot a_1) \oplus a_2 \oplus a_3
\]

All multiplication is done in \( GF(2^8) \) modulo the irreducible polynomial:

\[
m(x) = x^8 + x^4 + x^3 + x + 1
\]

This step is responsible for diffusion: a change in one byte quickly spreads to many bytes.

### 3.4 AddRoundKey

`AddRoundKey` XORs the state with a 128-bit round key derived from the original cipher key:

\[
\text{State}' = \text{State} \oplus \text{RoundKey}
\]

This is the only step that directly injects the secret key into the cipher.

### 3.5 Finite-Field Arithmetic

AES uses byte operations in \( GF(2^8) \). Addition is bitwise XOR. Multiplication is polynomial multiplication reduced modulo \( x^8 + x^4 + x^3 + x + 1 \) [1]. For example:

\[
57 \cdot 02 = AE
\]

because multiplying by \( x \) corresponds to a left shift, followed by reduction if the high bit overflows.

This field structure is what makes both the S-box and MixColumns mathematically well-defined.

## 4. Key Schedule

AES-128 uses a 128-bit key, so:

- \( N_k = 4 \) words
- \( N_b = 4 \) columns in the state
- \( N_r = 10 \) rounds

The main key is split into four 32-bit words:

\[
w_0, w_1, w_2, w_3
\]

The key schedule expands these into \( 4(N_r + 1) = 44 \) words:

\[
w_0, w_1, \dots, w_{43}
\]

Every four words form one round key. For AES-128, when \( i \mod 4 = 0 \),

\[
w_i = w_{i-4} \oplus \text{SubWord}(\text{RotWord}(w_{i-1})) \oplus \text{Rcon}[i/4]
\]

Otherwise,

\[
w_i = w_{i-4} \oplus w_{i-1}
\]

### 4.1 Example Key Expansion

Using the standard AES-128 key:

```text
Key = 00 01 02 03 04 05 06 07 08 09 0a 0b 0c 0d 0e 0f
```

the first four words are:

```text
w0 = 00010203
w1 = 04050607
w2 = 08090a0b
w3 = 0c0d0e0f
```

To compute \( w_4 \):

1. `RotWord(w3)` = `0d0e0f0c`
2. `SubWord(...)` = `d7ab76fe`
3. XOR with `Rcon[1] = 01000000` gives `d6ab76fe`
4. XOR with `w0 = 00010203`

So:

```text
w4 = d6aa74fd
```

This matches the first word of round key 1 in the NIST example [1].

## 5. Encryption Process

AES-128 encryption begins with an initial `AddRoundKey`, then performs:

- 9 main rounds of `SubBytes`, `ShiftRows`, `MixColumns`, `AddRoundKey`
- 1 final round of `SubBytes`, `ShiftRows`, `AddRoundKey`

The final round omits `MixColumns`.

### 5.1 Standard Test Vector

The following published test vector from FIPS 197 is used in this project [1]:

```text
Plaintext  = 00112233445566778899aabbccddeeff
Key        = 000102030405060708090a0b0c0d0e0f
Ciphertext = 69c4e0d86a7b0430d8cdb78070b4c55a
```

### 5.2 Initial Round

Initial state:

```text
00 11 22 33 44 55 66 77 88 99 aa bb cc dd ee ff
```

Round key 0:

```text
00 01 02 03 04 05 06 07 08 09 0a 0b 0c 0d 0e 0f
```

After initial `AddRoundKey`:

```text
00 10 20 30 40 50 60 70 80 90 a0 b0 c0 d0 e0 f0
```

### 5.3 Round 1 Worked Example

After `SubBytes`:

```text
63 ca b7 04 09 53 d0 51 cd 60 e0 e7 ba 70 e1 8c
```

After `ShiftRows`:

```text
63 53 e0 8c 09 60 e1 04 cd 70 b7 51 ba ca d0 e7
```

After `MixColumns`:

```text
5f 72 64 15 57 f5 bc 92 f7 be 3b 29 1d b9 f9 1a
```

Round key 1:

```text
d6 aa 74 fd d2 af 72 fa da a6 78 f1 d6 ab 76 fe
```

After round 1 `AddRoundKey`:

```text
89 d8 10 e8 85 5a ce 68 2d 18 43 d8 cb 12 8f e4
```

### 5.4 One MixColumns Arithmetic Example

Take the first round-1 shifted column:

\[
\begin{bmatrix}
63 \\
53 \\
e0 \\
8c
\end{bmatrix}
\]

The first output byte is:

\[
(02 \cdot 63) \oplus (03 \cdot 53) \oplus e0 \oplus 8c
\]

Using finite-field arithmetic:

- \( 02 \cdot 63 = c6 \)
- \( 03 \cdot 53 = (02 \cdot 53) \oplus 53 = a6 \oplus 53 = f5 \)

So:

\[
c6 \oplus f5 \oplus e0 \oplus 8c = 5f
\]

This is the first byte of the mixed column, matching the computed round state.

### 5.5 Full Round-by-Round State Trace

The complete state values for the FIPS 197 test vector are:

```text
After AddRoundKey(0): 00102030405060708090a0b0c0d0e0f0
Round 1 end:          89d810e8855ace682d1843d8cb128fe4
Round 2 end:          4915598f55e5d7a0daca94fa1f0a63f7
Round 3 end:          fa636a2825b339c940668a3157244d17
Round 4 end:          247240236966b3fa6ed2753288425b6c
Round 5 end:          c81677bc9b7ac93b25027992b0261996
Round 6 end:          c62fe109f75eedc3cc79395d84f9cf5d
Round 7 end:          d1876c0f79c4300ab45594add66ff41f
Round 8 end:          fde3bad205e5d0d73547964ef1fe37f1
Round 9 end:          bd6e7c3df2b5779e0b61216e8b10b689
Ciphertext:           69c4e0d86a7b0430d8cdb78070b4c55a
```

These values are useful in implementation testing because every round can be checked against the standard.

## 6. Decryption Process

AES decryption reverses encryption using inverse transformations:

- `InvShiftRows`
- `InvSubBytes`
- `AddRoundKey`
- `InvMixColumns`

The order is reversed round by round. The final encryption round omitted `MixColumns`, so the first decryption round also omits `InvMixColumns` until after the first key addition.

### 6.1 Inverse Operations

`InvShiftRows` rotates rows right instead of left.

`InvSubBytes` uses the inverse S-box, which reverses the affine transformation and multiplicative inversion.

`InvMixColumns` multiplies each column by the inverse matrix:

\[
\begin{bmatrix}
0e & 0b & 0d & 09 \\
09 & 0e & 0b & 0d \\
0d & 09 & 0e & 0b \\
0b & 0d & 09 & 0e
\end{bmatrix}
\]

`AddRoundKey` is its own inverse because:

\[
(x \oplus k) \oplus k = x
\]

This means the same XOR operation used in encryption is used again during decryption.

## 7. Security Analysis

AES-128 is based on confusion and diffusion rather than on a single number-theoretic hardness problem. Its security comes from the interaction of:

- a nonlinear S-box
- byte permutation across rows
- column mixing over \( GF(2^8) \)
- repeated key addition across rounds

The AES design was specifically intended to resist classical block-cipher attacks such as:

- differential cryptanalysis
- linear cryptanalysis
- interpolation attacks
- related forms of structural cryptanalysis

For full-round AES-128, no practical attack is known that breaks the cipher in real-world use faster than exhaustive key search. Reduced-round versions can sometimes be attacked more efficiently, which is one reason the round count matters [1], [4]. In practice, AES-128 is still considered secure when correctly implemented.

The main real-world weaknesses involving AES usually come from outside the core mathematics:

- weak passwords used to derive keys
- poor modes of operation
- IV reuse
- side-channel attacks such as timing, cache, power, or fault analysis
- implementation bugs

So the algorithm itself remains strong, but system design still matters.

## 8. Comparison with DES and 3DES

The paired algorithm for this project is DES / 3DES. The table below compares them with AES-128.

| Property | AES-128 | DES | 3DES / TDEA |
|---|---|---|---|
| Key size | 128 bits | 56 effective bits | 112 or 168 nominal bits |
| Block size | 128 bits | 64 bits | 64 bits |
| Number of rounds | 10 | 16 | 48 DES rounds internally |
| Structure | Substitution-permutation network | Feistel network | Repeated Feistel network |
| Standardized | 2001, effective 2002 | 1977 | 1999 in FIPS 46-3; later in SP 800-67 |
| Primary math | S-boxes, permutations, matrix mixing in \( GF(2^8) \) | Expansion, S-boxes, permutations, XOR | DES applied three times |
| Current status | Strong and widely used | Insecure due to brute-force feasibility | Legacy only; NIST withdrew SP 800-67 Rev. 2 on January 1, 2024 [3] |

DES is no longer secure because a 56-bit key is too small. 3DES improved security by applying DES three times, but it still inherits the 64-bit block size, which creates practical limitations for large-volume encryption. NIST withdrew the TDEA recommendation on January 1, 2024, which makes AES the clear modern standard for symmetric encryption in this comparison [3].

## 9. Conclusion

AES-128 is a mathematically structured block cipher that combines substitution, permutation, finite-field linear mixing, and repeated key addition to achieve both confusion and diffusion. Its 128-bit block size and 128-bit key provide much stronger protection than DES, and its design has remained secure under extensive public analysis.

The key schedule expands the main key into eleven round keys, and the encryption process transforms the state through ten carefully designed rounds. The decryption process exactly reverses those steps using inverse transformations. Compared with DES and 3DES, AES-128 offers stronger security, a more modern structure, and a better long-term security status.

This mathematical foundation also explains why changing the number of rounds is a meaningful Layer 2 enhancement: the round count directly affects how fully the cipher spreads and mixes changes in the plaintext. For that reason, the next stage of the project studies what happens when AES-128 is modified from 10 rounds to 14 rounds.

## References

[1] National Institute of Standards and Technology, *Advanced Encryption Standard (AES)*, FIPS PUB 197, Nov. 26, 2001, updated May 9, 2023. [Online]. Available: https://doi.org/10.6028/NIST.FIPS.197-upd1

[2] J. Daemen and V. Rijmen, *The Design of Rijndael: AES - The Advanced Encryption Standard*. Berlin, Germany: Springer, 2002.

[3] National Institute of Standards and Technology, *Recommendation for the Triple Data Encryption Algorithm (TDEA) Block Cipher*, SP 800-67 Rev. 2, Nov. 2017, withdrawn Jan. 1, 2024. [Online]. Available: https://doi.org/10.6028/NIST.SP.800-67r2

[4] C. Paar and J. Pelzl, *Understanding Cryptography: A Textbook for Students and Practitioners*. Berlin, Germany: Springer, 2010.

[5] D. Boneh and V. Shoup, *A Graduate Course in Applied Cryptography*, version 0.6, 2023. [Online]. Available: https://toc.cryptobook.us

[6] J. Katz and Y. Lindell, *Introduction to Modern Cryptography*, 3rd ed. Boca Raton, FL, USA: CRC Press, 2020.

[7] B. Schneier, *Applied Cryptography: Protocols, Algorithms, and Source Code in C*, 2nd ed. New York, NY, USA: Wiley, 1996.
