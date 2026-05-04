<?php
error_reporting(E_ALL);
ini_set('log_errors',1);
ini_set('error_log',__DIR__.'/error_log.txt');
set_time_limit(300);


$z1='zzzzzzz'; #توكنك

$z2='https://t.me/Z_O_Z_0o0/36'; #رابط الصورة 
$z3='https://zecora0.serv00.net/ai/NanoBanana.php'; #لا تغيره
$z4='CAACAgIAAxkBAAERGrpp6qpwhZeU1z7ksy3kgUrtPadzwAACQgEAAs0bMAgEAoCtK287vjsE'; #املصق التحميل 

if(!file_exists('data')) mkdir('data',0755,true);
$z5=__DIR__.'/data/duplicate_cache.db';
$zc=new PDO("sqlite:{$z5}");
$zc->setAttribute(PDO::ATTR_ERRMODE,PDO::ERRMODE_EXCEPTION);
$zc->exec("CREATE TABLE IF NOT EXISTS requests (hash TEXT PRIMARY KEY, created_at INTEGER)");
$zc->exec("CREATE TABLE IF NOT EXISTS processing (user_id INTEGER PRIMARY KEY, started_at INTEGER)");

function ze($method,$datas=[]){
    global$z1;
    $url="https://api.telegram.org/bot{$z1}/{$method}";
    $ch=curl_init();
    curl_setopt_array($ch,[
        CURLOPT_URL=>$url,
        CURLOPT_RETURNTRANSFER=>true,
        CURLOPT_POSTFIELDS=>$datas,
        CURLOPT_TIMEOUT=>30,
        CURLOPT_CONNECTTIMEOUT=>10,
        CURLOPT_SSL_VERIFYPEER=>false
    ]);
    $res=curl_exec($ch);
    curl_close($ch);
    return json_decode($res,true);
}

function zec($uid,$act='check'){
    global$zc;
    $now=time();
    $zc->exec("DELETE FROM processing WHERE started_at < ".($now-300));
    if($act==='unlock'){
        $stmt=$zc->prepare("DELETE FROM processing WHERE user_id = ?");
        $stmt->execute([$uid]);
        return true;
    }
    $stmt=$zc->prepare("SELECT 1 FROM processing WHERE user_id = ?");
    $stmt->execute([$uid]);
    if($stmt->fetchColumn()) return false;
    if($act==='lock'){
        $stmt=$zc->prepare("INSERT OR REPLACE INTO processing (user_id, started_at) VALUES (?, ?)");
        $stmt->execute([$uid,$now]);
        return true;
    }
    return true;
}

$zinp=file_get_contents('php://input');
if(empty($zinp)){
    if(isset($_GET['test'])) echo "Bot is working!";
    exit;
}
$zupd=json_decode($zinp,true);
if(!$zupd) exit;

$zmsg=$zupd['message']??null;
$zcbq=$zupd['callback_query']??null;
$zch=$zmsg['chat']['id']??$zcbq['message']['chat']['id']??null;
$zfr=$zmsg['from']['id']??$zcbq['from']['id']??null;
$zmid=$zmsg['message_id']??$zcbq['message']['message_id']??null;
$ztx=$zmsg['text']??null;
$zda=$zcbq['data']??null;
$zpho=$zmsg['photo']??null;
$zsd=$zcbq['id']??null;

if(!$zfr) exit;
if(isset($zcbq)) ze('answerCallbackQuery',['callback_query_id'=>$zsd]);

if(isset($zmsg)&&isset($ztx)){
    $hash=md5($zch.'_'.$ztx);
    $now=time();
    $zc->exec("DELETE FROM requests WHERE created_at < ".($now-5));
    $stmt=$zc->prepare("SELECT 1 FROM requests WHERE hash = ?");
    $stmt->execute([$hash]);
    if($stmt->fetchColumn()) exit;
    $stmt=$zc->prepare("INSERT INTO requests (hash, created_at) VALUES (?, ?)");
    $stmt->execute([$hash,$now]);
}

if(!zec($zfr,'check')) exit;

$zstf="data/{$zfr}.json";
$zstd=file_exists($zstf)?json_decode(file_get_contents($zstf),true):[];

$zmod=['NanoBanana'=>'NanoBanana','NanoBanana2'=>'NanoBanana 2','NanoBananaPro'=>'NanoBanana Pro'];
$zrat=['1:1'=>'1:1','1:4'=>'1:4','1:8'=>'1:8','2:3'=>'2:3','3:2'=>'3:2','3:4'=>'3:4','4:1'=>'4:1','4:3'=>'4:3','4:5'=>'4:5','5:4'=>'5:4','8:1'=>'8:1','9:16'=>'9:16','16:9'=>'16:9','21:9'=>'21:9','auto'=>'auto'];
$zres=['1K'=>'1K','2K'=>'2K','4K'=>'4K'];

if(isset($ztx)&&$ztx=="/start"){
    if(file_exists($zstf)) unlink($zstf);
    $zcap="<b>Hi I'm NanoBanana <tg-emoji emoji-id=\"6003660622431001221\">👋</tg-emoji></b>\n<b>I offer advanced artificial intelligence solutions with highest quality standards. <tg-emoji emoji-id=\"6003330781827570462\">👀</tg-emoji></b>\n<b>Restrictions and behavior <tg-emoji emoji-id=\"6001423434096057208\">🤬</tg-emoji> :</b>\n<blockquote>• Restrictions No rights violations or protected material.\n• Some precise requests may require multiple adjustment experiments.</blockquote>";
    ze('sendPhoto',[
        'chat_id'=>$zch,
        'photo'=>$z2,
        'caption'=>$zcap,
        'parse_mode'=>'HTML',
        'has_spoiler'=>true,
        'reply_markup'=>json_encode(['inline_keyboard'=>[[['text'=>'• Create image •','callback_data'=>'create_image'],['text'=>'• Edit image •','callback_data'=>'edit_image']]]])
    ]);
    exit;
}

if(isset($zda)&&$zda=='back'){
    if(file_exists($zstf)) unlink($zstf);
    ze('deleteMessage',['chat_id'=>$zch,'message_id'=>$zmid]);
    $zcap="<b>Hi I'm NanoBanana <tg-emoji emoji-id=\"6003660622431001221\">👋</tg-emoji></b>\n<b>I offer advanced artificial intelligence solutions with highest quality standards. <tg-emoji emoji-id=\"6003330781827570462\">👀</tg-emoji></b>\n<b>Restrictions and behavior <tg-emoji emoji-id=\"6001423434096057208\">🤬</tg-emoji> :</b>\n<blockquote>• Restrictions No rights violations or protected material.\n• Some precise requests may require multiple adjustment experiments.</blockquote>";
    $zkbd=['inline_keyboard'=>[[['text'=>'• Create image •','callback_data'=>'create_image'],['text'=>'• Edit image •','callback_data'=>'edit_image']]]];
    ze('sendPhoto',['chat_id'=>$zch,'photo'=>$z2,'caption'=>$zcap,'parse_mode'=>'HTML','reply_markup'=>json_encode($zkbd)]);
    exit;
}

if(isset($zda)&&($zda==='create_image'||$zda==='edit_image')){
    $zmode=($zda==='create_image')?'create':'edit';
    $zstd=['mode'=>$zmode,'step'=>'choose_model'];
    file_put_contents($zstf,json_encode($zstd));
    $ztmsg="<b>• Choose the AI model :</b> <tg-emoji emoji-id=\"6003492753634237241\">😘</tg-emoji>";
    $zkbd=['inline_keyboard'=>[]];
    $zkeys=array_keys($zmod);
    for($i=0;$i<count($zkeys);$i+=2){
        $row=[];
        $row[]=['text'=>$zmod[$zkeys[$i]],'callback_data'=>"set_model|{$zkeys[$i]}"];
        if(isset($zkeys[$i+1])) $row[]=['text'=>$zmod[$zkeys[$i+1]],'callback_data'=>"set_model|{$zkeys[$i+1]}"];
        $zkbd['inline_keyboard'][]=$row;
    }
    $zkbd['inline_keyboard'][]=[['text'=>'• Back •','callback_data'=>'back']];
    ze('editMessageCaption',['chat_id'=>$zch,'message_id'=>$zmid,'caption'=>$ztmsg,'parse_mode'=>'HTML','reply_markup'=>json_encode($zkbd)]);
    exit;
}

if(isset($zda)&&strpos($zda,'set_model|')===0){
    $zmodel=explode('|',$zda)[1];
    $zstd=file_exists($zstf)?json_decode(file_get_contents($zstf),true):[];
    $zstd['model']=$zmodel;
    $zstd['step']='choose_ratio';
    file_put_contents($zstf,json_encode($zstd));
    $ztmsg="<b>• Choose ratio :</b> <tg-emoji emoji-id=\"6003330781827570462\">👀</tg-emoji>";
    $zkbd=['inline_keyboard'=>[]];
    $zrkeys=array_keys($zrat);
    for($i=0;$i<count($zrkeys);$i+=3){
        $row=[];
        for($j=0;$j<3;$j++) if(isset($zrkeys[$i+$j])){$v=$zrkeys[$i+$j];$row[]=['text'=>$zrat[$v],'callback_data'=>"set_ratio|$v"];}
        $zkbd['inline_keyboard'][]=$row;
    }
    $zkbd['inline_keyboard'][]=[['text'=>'• Back •','callback_data'=>'back']];
    ze('editMessageCaption',['chat_id'=>$zch,'message_id'=>$zmid,'caption'=>$ztmsg,'parse_mode'=>'HTML','reply_markup'=>json_encode($zkbd)]);
    exit;
}

if(isset($zda)&&strpos($zda,'set_ratio|')===0){
    $zratio=explode('|',$zda)[1];
    $zstd=file_exists($zstf)?json_decode(file_get_contents($zstf),true):[];
    $zstd['ratio']=$zratio;
    $zstd['step']='choose_res';
    file_put_contents($zstf,json_encode($zstd));
    $ztmsg="<b>• Choose resolution :</b> <tg-emoji emoji-id=\"6003675891039738414\">😅</tg-emoji>";
    $zkbd=['inline_keyboard'=>[]];
    $zreskeys=array_keys($zres);
    for($i=0;$i<count($zreskeys);$i+=2){
        $row=[];
        for($j=0;$j<2;$j++) if(isset($zreskeys[$i+$j])){$v=$zreskeys[$i+$j];$row[]=['text'=>$zres[$v],'callback_data'=>"set_res|$v"];}
        $zkbd['inline_keyboard'][]=$row;
    }
    $zkbd['inline_keyboard'][]=[['text'=>'• Back •','callback_data'=>'back']];
    ze('editMessageCaption',['chat_id'=>$zch,'message_id'=>$zmid,'caption'=>$ztmsg,'parse_mode'=>'HTML','reply_markup'=>json_encode($zkbd)]);
    exit;
}

if(isset($zda)&&strpos($zda,'set_res|')===0){
    $zresol=explode('|',$zda)[1];
    $zstd=file_exists($zstf)?json_decode(file_get_contents($zstf),true):[];
    $zstd['res']=$zresol;
    if(!isset($zstd['ratio'])) $zstd['ratio']='1:1';
    if(!isset($zstd['model'])) $zstd['model']='NanoBanana2';
    if(!isset($zstd['mode'])){unlink($zstf);exit;}
    $zmode=$zstd['mode'];
    $zstd['step']=($zmode==='create')?'awaiting_text':'awaiting_image';
    file_put_contents($zstf,json_encode($zstd));
    $zmd=$zmod[$zstd['model']]??$zstd['model'];
    $zem=($zmode==='create')?'<tg-emoji emoji-id="6001051949489724852">🌹</tg-emoji>':'<tg-emoji emoji-id="6001102535614537900">🕺</tg-emoji>';
    $zea=($zmode==='create')?'<tg-emoji emoji-id="6003470660322466579">👨‍💻</tg-emoji>':'<tg-emoji emoji-id="6001111189973639198">😀</tg-emoji>';
    $zat=($zmode==='create')?'Send the text to create your image':'Send the image to edit';
    $znt="<b>Model :</b> $zmd $zem\n<b>Ratio :</b> {$zstd['ratio']} | <b>Res :</b> $zresol\n\n<b>$zat $zea</b>";
    ze('editMessageCaption',['chat_id'=>$zch,'message_id'=>$zmid,'caption'=>$znt,'parse_mode'=>'HTML','reply_markup'=>json_encode(['inline_keyboard'=>[[['text'=>'• Back •','callback_data'=>'back']]])]);
    exit;
}

if(isset($zstd['step'])&&$zstd['step']==='awaiting_text'&&isset($zstd['mode'])&&$zstd['mode']==='create'&&$ztx&&$ztx!=='/start'){
    if(!zec($zfr,'lock')) exit;
    $zcur=$zstd;
    if(file_exists($zstf)) unlink($zstf);
    $zmodel=$zcur['model']??'NanoBanana2';
    $zratio=$zcur['ratio']??'1:1';
    $zresol=$zcur['res']??'1K';
    $zapim=($zmodel==='NanoBananaPro')?'NanoBanana2':$zmodel;
    $zstm=ze('sendSticker',['chat_id'=>$zch,'sticker'=>$z4]);
    $zstid=$zstm['result']['message_id']??null;
    $zpdata=http_build_query(['text'=>$ztx,'model'=>$zapim,'ratio'=>$zratio,'res'=>$zresol]);
    $zchcurl=curl_init();
    curl_setopt_array($zchcurl,[CURLOPT_URL=>$z3,CURLOPT_RETURNTRANSFER=>true,CURLOPT_POST=>true,CURLOPT_POSTFIELDS=>$zpdata,CURLOPT_TIMEOUT=>120,CURLOPT_SSL_VERIFYPEER=>false]);
    $zresp=curl_exec($zchcurl);
    $zhttp=curl_getinfo($zchcurl,CURLINFO_HTTP_CODE);
    curl_close($zchcurl);
    if($zstid) ze('deleteMessage',['chat_id'=>$zch,'message_id'=>$zstid]);
    if($zresp&&$zhttp==200){
        $zresarr=json_decode($zresp,true);
        if(isset($zresarr['success'])&&$zresarr['success']&&isset($zresarr['url'])){
            $zmd=$zmod[$zcur['model']]??$zcur['model'];
            $zcap="<b>Model: $zmd <tg-emoji emoji-id=\"6001051949489724852\">🌹</tg-emoji>\nRatio: $zratio | Res: {$zresarr['resolution']}</b>";
            ze('sendPhoto',['chat_id'=>$zch,'photo'=>$zresarr['url'],'caption'=>$zcap,'parse_mode'=>'HTML','has_spoiler'=>true,'reply_markup'=>json_encode(['inline_keyboard'=>[[['text'=>'• Back •','callback_data'=>'back']]])]);
        }else ze('sendMessage',['chat_id'=>$zch,'text'=>"<b>It happened Error <tg-emoji emoji-id=\"6001087142451748852\">😔</tg-emoji></b>",'parse_mode'=>'HTML','reply_markup'=>json_encode(['inline_keyboard'=>[[['text'=>'• Back •','callback_data'=>'back']]])]);
    }else ze('sendMessage',['chat_id'=>$zch,'text'=>"<b>It happened Error <tg-emoji emoji-id=\"6001436301818076004\">😱</tg-emoji></b>",'parse_mode'=>'HTML','reply_markup'=>json_encode(['inline_keyboard'=>[[['text'=>'• Back •','callback_data'=>'back']]])]);
    zec($zfr,'unlock');
    exit;
}

if(isset($zstd['step'])&&$zstd['step']==='awaiting_image'&&isset($zstd['mode'])&&$zstd['mode']==='edit'&&$zpho){
    $zfid=end($zpho)['file_id'];
    $zfinfo=ze('getFile',['file_id'=>$zfid]);
    if(isset($zfinfo['ok'])&&$zfinfo['ok']&&isset($zfinfo['result']['file_path'])){
        $zlink='https://api.telegram.org/file/bot'.$z1.'/'.$zfinfo['result']['file_path'];
        $zstd['image']=$zlink;
        $zstd['step']='awaiting_text_edit';
        file_put_contents($zstf,json_encode($zstd));
        ze('sendMessage',['chat_id'=>$zch,'text'=>"<b>Image received! Now send the editing text <tg-emoji emoji-id=\"6003646513463434273\">😀</tg-emoji></b>",'parse_mode'=>'HTML','reply_markup'=>json_encode(['inline_keyboard'=>[[['text'=>'• Back •','callback_data'=>'back']]])]);
    }
    exit;
}

if(isset($zstd['step'])&&$zstd['step']==='awaiting_text_edit'&&isset($zstd['mode'])&&$zstd['mode']==='edit'&&$ztx&&isset($zstd['image'])){
    if(!zec($zfr,'lock')) exit;
    $zcur=$zstd;
    if(file_exists($zstf)) unlink($zstf);
    $zmodel=$zcur['model']??'NanoBanana2';
    $zratio=$zcur['ratio']??'1:1';
    $zresol=$zcur['res']??'1K';
    $zapim=($zmodel==='NanoBananaPro')?'NanoBanana2':$zmodel;
    $zstm=ze('sendSticker',['chat_id'=>$zch,'sticker'=>$z4]);
    $zstid=$zstm['result']['message_id']??null;
    $zpdata=http_build_query(['text'=>$ztx,'model'=>$zapim,'links'=>$zcur['image'],'ratio'=>$zratio,'res'=>$zresol]);
    $zchcurl=curl_init();
    curl_setopt_array($zchcurl,[CURLOPT_URL=>$z3,CURLOPT_RETURNTRANSFER=>true,CURLOPT_POST=>true,CURLOPT_POSTFIELDS=>$zpdata,CURLOPT_TIMEOUT=>120,CURLOPT_SSL_VERIFYPEER=>false]);
    $zresp=curl_exec($zchcurl);
    $zhttp=curl_getinfo($zchcurl,CURLINFO_HTTP_CODE);
    curl_close($zchcurl);
    if($zstid) ze('deleteMessage',['chat_id'=>$zch,'message_id'=>$zstid]);
    if($zresp&&$zhttp==200){
        $zresarr=json_decode($zresp,true);
        if(isset($zresarr['success'])&&$zresarr['success']&&isset($zresarr['url'])){
            $zmd=$zmod[$zcur['model']]??$zcur['model'];
            $zcap="<b>Model: $zmd <tg-emoji emoji-id=\"6001051949489724852\">🌹</tg-emoji>\nRatio: $zratio | Res: {$zresarr['resolution']}</b>";
            ze('sendPhoto',['chat_id'=>$zch,'photo'=>$zresarr['url'],'caption'=>$zcap,'parse_mode'=>'HTML','has_spoiler'=>true,'reply_markup'=>json_encode(['inline_keyboard'=>[[['text'=>'• Back •','callback_data'=>'back']]])]);
        }else ze('sendMessage',['chat_id'=>$zch,'text'=>"<b>It happened Error <tg-emoji emoji-id=\"6001087142451748852\">😔</tg-emoji></b>",'parse_mode'=>'HTML','reply_markup'=>json_encode(['inline_keyboard'=>[[['text'=>'• Back •','callback_data'=>'back']]])]);
    }else ze('sendMessage',['chat_id'=>$zch,'text'=>"<b>It happened Error <tg-emoji emoji-id=\"6001436301818076004\">😱</tg-emoji></b>",'parse_mode'=>'HTML','reply_markup'=>json_encode(['inline_keyboard'=>[[['text'=>'• Back •','callback_data'=>'back']]])]);
    zec($zfr,'unlock');
    exit;
}

if(isset($ztx)&&$ztx!=='/start'){
    if(!file_exists($zstf)&&zec($zfr,'check')) ze('sendMessage',['chat_id'=>$zch,'text'=>"<b>Hi friend start the bot and enjoy your time <tg-emoji emoji-id=\"6001524374417447769\">😛</tg-emoji></b>",'parse_mode'=>'HTML','reply_markup'=>json_encode(['inline_keyboard'=>[[['text'=>'• Start •','callback_data'=>'back']]])]);
    exit;
}