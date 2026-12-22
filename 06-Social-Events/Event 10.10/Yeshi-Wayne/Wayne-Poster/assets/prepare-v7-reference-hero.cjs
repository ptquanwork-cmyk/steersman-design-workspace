const fs=require('fs'),path=require('path'),sharp=require('C:/Users/quanp/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/sharp');
const root=path.resolve(__dirname,'..'),dir=path.join(root,'V7/assets');
const W=2160,H=2700;
const faceBody='M461 435 C442 439 421 450 407 468 C394 484 392 504 397 527 C400 547 411 564 423 579 C431 598 440 614 452 629 C461 644 478 656 488 667 L490 681 C463 678 443 681 421 690 L413 717 L405 722 L396 752 L367 862 L351 899 L313 916 L709 919 C713 890 718 862 727 844 C737 867 758 882 797 885 L815 884 L836 766 L840 723 C826 700 817 677 807 653 L790 616 L775 627 L756 651 L739 666 C718 672 706 680 690 688 C672 678 654 675 635 676 L621 668 C614 642 612 618 609 596 C612 578 614 558 611 545 C616 536 614 521 608 513 L604 489 C593 469 582 451 560 440 C539 431 520 429 498 430 C484 427 472 429 461 435 Z';
const leftArm='M348 596 Q367 590 377 601 L382 610 Q391 602 401 610 Q412 620 401 637 C411 650 409 661 414 672 C418 684 416 693 419 704 C422 715 416 725 407 733 L371 750 L368 783 L359 816 L360 844 C360 868 344 895 318 909 L295 915 L290 842 L288 785 L295 743 L305 715 L306 693 Q302 677 308 667 Q304 655 310 648 Q310 637 323 632 L342 627 L342 616 L338 607 Q338 600 348 596 Z';
const rightArm='M724 500 Q738 495 750 502 L752 509 C772 510 786 522 794 535 C798 547 798 556 793 565 C798 576 792 586 789 594 L782 615 L791 645 L803 670 L827 713 L840 738 L832 787 L812 841 L796 878 C767 883 741 868 733 844 L722 814 L724 775 L746 746 L770 697 L779 644 L766 622 L753 610 L726 600 L712 586 L700 576 Q691 563 693 553 Q686 543 693 535 Q690 526 700 519 L710 511 L711 503 Z';
const excludedFlying='M349 745 C358 731 382 724 407 718 L426 737 L438 771 L467 876 C472 893 463 905 440 911 C415 920 391 916 383 897 L357 800 Z';
const excludedHoppy='M705 598 C723 588 748 588 766 599 L782 625 L789 780 Q787 808 742 813 Q684 813 680 790 L684 659 Q687 621 705 598 Z';
async function clippedPhoto(file,w,h,p){
 const rgb=await sharp(file).ensureAlpha().raw().toBuffer();
 const m=await sharp(Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'"><path fill="white" d="'+p+'"/></svg>')).ensureAlpha().extractChannel(3).raw().toBuffer();
 for(let i=0;i<w*h;i++)rgb[i*4+3]=m[i];
 return sharp(rgb,{raw:{width:w,height:h,channels:4}}).png().toBuffer();
}
(async()=>{
fs.mkdirSync(dir,{recursive:true});
const p=faceBody+' '+leftArm+' '+rightArm;
const msvg='<svg xmlns="http://www.w3.org/2000/svg" width="2160" height="2700" viewBox="0 0 1080 1350"><defs><mask id="m"><rect width="1080" height="1350" fill="black"/>'+[faceBody,leftArm,rightArm].map(d=>'<path d="'+d+'" fill="white"/>').join('')+'<path d="'+excludedFlying+' '+excludedHoppy+'" fill="black"/></mask></defs><rect width="1080" height="1350" fill="white" mask="url(#m)"/></svg>';
let mask=await sharp(Buffer.from(msvg)).ensureAlpha().extractChannel(3).raw().toBuffer();
const menus=await sharp(path.join(root,'V5/assets/protected-menu-mask.png')).resize(W,H).toColourspace('b-w').raw().toBuffer();
for(let i=0;i<W*H;i++)if(menus[i]>0)mask[i]=0;
// The reference poster contains artwork beneath the elbow and at its footer.
// Keep those pixels out of the insert so the V6 artwork remains visible.
const clean=await sharp(Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="2160" height="2700" viewBox="0 0 1080 1350"><path fill="white" d="M313 916 L382 916 L368 877 Q357 903 313 916 Z"/><rect y="913" width="1080" height="437"/></svg>')).ensureAlpha().extractChannel(3).raw().toBuffer();
for(let i=0;i<W*H;i++)if(clean[i]>0)mask[i]=0;
const rgb=await sharp(path.join(root,'V3/Wayne-10.10-V3-2160x2700.png')).ensureAlpha().raw().toBuffer();
for(let i=0;i<W*H;i++){rgb[i*4+3]=mask[i];if(!mask[i])rgb[i*4]=rgb[i*4+1]=rgb[i*4+2]=0;}
await sharp(rgb,{raw:{width:W,height:H,channels:4}}).extract({left:540,top:820,width:1180,height:1040}).png().toFile(path.join(dir,'reference-hero-without-labels.png'));
const flying=await clippedPhoto(path.join(root,'V4/assets/source-flying-crop.png'),280,650,'M53 280 Q112 284 171 261 Q184 279 183 318 L180 493 Q180 540 158 550 Q111 566 68 552 Q45 546 46 501 L46 345 Q44 309 53 280Z');
const hoppy=await clippedPhoto(path.join(root,'V4/assets/source-hoppy-crop.png'),420,730,'M145 267 Q203 257 257 244 Q281 273 285 313 L282 519 Q278 608 257 634 Q235 666 176 653 L111 641 Q83 635 89 602 L103 419 Q112 300 145 267Z');
await sharp(flying).trim({threshold:2}).png().toFile(path.join(dir,'flying-original-body.png'));
await sharp(hoppy).trim({threshold:2}).png().toFile(path.join(dir,'hoppy-original-body.png'));
fs.writeFileSync(path.join(dir,'hero-mask.svg'),msvg);
console.log('Extracted existing reference pixels, isolated supplied photographic bottle bodies');
})().catch(e=>{console.error(e);process.exit(1)});
