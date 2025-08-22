def cekGanjilGenap(huruf: int) -> str:
    if huruf % 2 == 0:
        return "genap"
    else:
        return "ganjil"
    
def main():
    try:
        # inputan dari pengguna
        huruf = int(input("masukan bilangan bulat: "))

        # panggil fungsi cek diatas
        hasil = cekGanjilGenap(huruf)

        # tampilkan hasil
        print("helloworld")

    except ValueError:
        print("inputan bukan bilangan bulat, masukan bilangan bulat")

if __name__ == "__main__":
    main()