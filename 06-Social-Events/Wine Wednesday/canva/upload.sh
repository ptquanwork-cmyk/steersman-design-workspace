# usage: bash canva/upload.sh <urls file> <first line no. in upload_list>
i=$2
while read -r url; do
  f=$(sed -n "${i}p" ${3:-canva/upload_list.txt})
  r=$(curl -s -X POST -H "Content-Type: application/octet-stream" --data-binary "@$f" "$url")
  echo "$f $r" | tee -a ${4:-canva/media.txt}
  i=$((i+1))
done < "$1"
