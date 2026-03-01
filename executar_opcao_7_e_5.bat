@echo off
chcp 65001 >nul
cd /d "G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS"
echo 7 > input.txt
echo 5 >> input.txt
"C:\Users\lenil\AppData\Local\Programs\Python\Python313\python.exe" "G:\Outros computadores\DELL ALIENWARE\python\Blessed_Quiz\ENVIADOR DE VIDEOS\BlessedQuizz_Short_youtube_sender_Choicer_V26.py" < input.txt
del input.txt
